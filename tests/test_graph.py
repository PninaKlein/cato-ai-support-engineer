"""Graph wiring tests with a fake LLM (no network), plus one live `llm` test for SC-01."""

import json

import pytest

from src import config, llm, storage
from src.agents.state import Resolution, Triage
from src.graph import run_turn

SC01_EMAIL = "tal.kowalski@atlas-eng.com"
SC01_MESSAGE = (
    "Since we swapped our core switch to a Nexus 9k the BGP session to the Socket at our Austin "
    "office flaps every few minutes with hold timer expired. Our timers are 10/30."
)


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.sqlite")


@pytest.fixture
def fake_llm(monkeypatch):
    """Replace llm.call; record prompts. Set fake.triage to control the triage answer."""

    class Fake:
        prompts: list[str] = []
        triage = Triage(product_area="routing", priority="P2", site_id="S-1007-01",
                        needs_scoping=False, summary="BGP flap at Austin")
        fail: set[str] = set()

        def __call__(self, schema, system, user, *, conversation_id, turn, step):
            self.prompts.append(system + user)
            if step in self.fail:
                raise RuntimeError("boom")
            if schema is Triage:
                return self.triage.model_copy()
            return Resolution(reply=f"reply to turn {turn}", action="needs_info", citations=["telemetry:bgp_status"])

    fake = Fake()
    fake.prompts = []
    monkeypatch.setattr(llm, "call", fake)
    return fake


def _rows(kind: str | None = None) -> list[dict]:
    conn = storage.connect()
    conn.row_factory = lambda c, r: {d[0]: v for d, v in zip(c.description, r)}
    try:
        rows = conn.execute("SELECT * FROM traces ORDER BY id").fetchall()
    finally:
        conn.close()
    return [r for r in rows if kind is None or r["kind"] == kind]


def test_pipeline_runs_all_nodes_in_order(fake_llm):
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert (r.turn, r.reply, r.action, r.customer_id, r.errors) == (1, "reply to turn 1", "needs_info", "ACC-1007", [])
    steps = [row["step"] for row in _rows() if row["kind"] in ("agent", "reply")]
    assert steps[:2] == ["guardrail_in", "triage"]
    assert set(steps[2:4]) == {"diagnostics", "knowledge"}  # parallel branches
    assert steps[4:] == ["resolution", "guardrail_out"]
    reply = _rows("reply")[0]
    assert reply["step"] == "guardrail_out"
    assert json.loads(reply["output"])["history"] == [{"role": "agent", "text": "reply to turn 1"}]


def test_routing_calls_bgp_tools_for_the_triaged_site(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    tool_rows = [r for r in _rows("tool") if r["step"] != "find_account_by_email" and r["step"] != "list_sites"]
    assert [r["step"] for r in tool_rows] == ["get_site_status", "get_bgp_status", "get_events"]
    assert all(json.loads(r["input"])["site_id"] == "S-1007-01" for r in tool_rows)
    assert all((r["conversation_id"], r["turn"]) == ("c1", 1) for r in tool_rows)
    diag = json.loads(next(r for r in _rows("agent") if r["step"] == "diagnostics")["output"])
    bgp = next(e for e in diag["diagnostics"]["evidence"] if e["tool"] == "get_bgp_status")
    assert bgp["data"]["neighbors"][0]["routes_count"] == 1024


def test_registered_admin_contact_never_reaches_the_llm(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert fake_llm.prompts and not any("sysadmin@atlas-eng.com" in p for p in fake_llm.prompts)


def test_site_of_another_customer_is_dropped(fake_llm):
    fake_llm.triage = Triage(product_area="cloud", priority="P2", site_id="S-1002-03",  # ACC-1002's site
                             needs_scoping=False, summary="tunnel down")
    run_turn("c1", SC01_EMAIL, "Our AWS tunnel S-1002-03 is down")
    assert not [r for r in _rows("tool") if r["step"] in ("get_site_status", "get_ipsec_status")]
    diag = json.loads(next(r for r in _rows("agent") if r["step"] == "diagnostics")["output"])
    assert diag["diagnostics"]["note"] == "no site identified; ask which site"


def test_unknown_requester_gets_no_telemetry(fake_llm):
    r = run_turn("c1", "someone@gmail.com", "Reset MFA for our admin please")
    assert r.customer_id is None
    assert [row["step"] for row in _rows("tool")] == ["find_account_by_email"]


def test_knowledge_reports_not_built(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    row = next(r for r in _rows("agent") if r["step"] == "knowledge")
    assert json.loads(row["output"])["knowledge"]["status"] == "not_built"


def test_second_turn_continues_the_conversation(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    r2 = run_turn("c1", SC01_EMAIL, "Which timers should we use?")
    assert r2.turn == 2 and r2.reply == "reply to turn 2"
    assert "BGP session to the Socket" in fake_llm.prompts[-1]  # turn 1 is in the resolution context
    assert run_turn("c2", SC01_EMAIL, "hello").turn == 1  # other conversation starts fresh


def test_llm_failure_degrades_to_escalation(fake_llm):
    fake_llm.fail = {"resolution"}
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert r.action == "escalate_human" and r.errors == ["resolution: RuntimeError"]


@pytest.mark.llm
def test_sc01_live():
    r = run_turn("live-sc01", SC01_EMAIL, SC01_MESSAGE)
    assert r.reply and r.action in ("auto_resolve", "needs_info", "human_approval", "escalate_sev1", "escalate_human")
    assert r.customer_id == "ACC-1007" and r.errors == []
