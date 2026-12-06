"""Smoke tests for the Streamlit demo (ADR-009), run headless with AppTest against a temporary database."""

import pytest
from streamlit.testing.v1 import AppTest

from src import approvals, config, tickets

APP = str(config.ROOT / "src" / "app.py")


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.sqlite")
    approvals._graph.cache_clear()


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    return at


def _file() -> str:
    return approvals.file("c1", 1, "credit", {"customer_id": "ACC-1011", "requester_email": "nina.haddad@meridian-air.com",
                                               "details": "INC-4471, 6h outage"})


def test_app_loads_with_account_from_data():
    at = _app()
    assert at.sidebar.selectbox[0].value == "tal.kowalski@atlas-eng.com"  # SC-01 first
    assert [m.value for m in at.sidebar.metric] == ["ACC-1007", "Standard"]


def test_approve_with_edited_details_updates_the_row():
    a = _file()
    at = _app()
    at.text_area(key=f"details-{a}").input("INC-4471, 6h outage, credit $2,400").run()
    at.button(key=f"approve-{a}").click().run()
    row = approvals.get(a)
    assert row["status"] == "edited" and row["executed_at"] and row["reviewer"] == "demo-reviewer"
    assert row["payload"]["details"] == "INC-4471, 6h outage"
    assert row["edited_payload"]["details"] == "INC-4471, 6h outage, credit $2,400"
    assert not at.text_area  # list refreshed: nothing pending


def test_reject_updates_the_row():
    a = _file()
    _app().button(key=f"reject-{a}").click().run()
    row = approvals.get(a)
    assert row["status"] == "rejected" and row["executed_at"] is None


def test_unverified_mfa_request_is_labelled():
    approvals.file("c1", 1, "mfa_reset", {"customer_id": None, "requester_email": "mark@gmail.com",
                                          "details": "CEO MFA", "verified": False, "flags": []})
    at = _app()
    assert any("unverified" in m.value and "unidentified sender" in m.value for m in at.markdown)


def test_tickets_tab_lists_open_tickets():
    tid, status, _ = tickets.open_or_get("c1", 1, "security", account_id="ACC-1004", site_id=None, severity="P2",
                                       summary="C2 allowlist request", evidence={"findings": [], "citations": ["POL-SEC"]})
    at = _app()
    assert status == "created" and "Tickets (1)" in [t.label for t in at.tabs]
    [df] = [d.value for d in at.dataframe if "queue" in d.value.columns]
    assert list(df["id"]) == [tid] and list(df["queue"]) == ["security"]


def test_ops_report_tab_uses_the_report_function():
    at = _app()
    assert "Ops report" in [t.label for t in at.tabs]
    assert any(m.value.startswith("# Daily operations report: 2026-08-28") for m in at.markdown)


def test_chat_shows_numbered_citations_and_sources(monkeypatch):
    from src import llm, retrieval
    from src.agents.state import Resolution, Triage
    from src.ingestion.chunk import Chunk
    from src.retrieval import Hit, SearchResult

    slug, url = "xops-network-playbook-bgp-prefix-exhaustion", "https://knowledge.catonetworks.com/x"
    chunk = Chunk(chunk_id=f"{slug}#3", source="kb", slug=slug, section="Check BGP Status", url=url, updated=None,
                  sha256="h", text="XOps Network Playbook - BGP Prefix Exhaustion > Check BGP Status\n\nlimit 1024")
    hit = Hit(**chunk.model_dump(include={"chunk_id", "source", "slug", "section", "url", "text"}),
              fused_score=0.03, rerank_score=6.0)
    monkeypatch.setattr(retrieval, "search", lambda *a, **k: SearchResult(hits=[hit], below_threshold=False))
    monkeypatch.setattr(retrieval, "assemble", lambda f, q: [chunk])
    monkeypatch.setattr(llm, "call", lambda schema, *a, **k: Triage(
        product_area="routing", priority="P2", site_id="S-1007-01", needs_scoping=False, summary="BGP flap")
        if schema is Triage else Resolution(reply=f"The limit is reached ({slug}, telemetry:bgp_status). It costs $0.",
                                            action="auto_resolve", citations=[slug, "telemetry:bgp_status"]))
    at = _app()
    at.chat_input[0].set_value("Our BGP session flaps").run()
    texts = [m.value for m in at.markdown]
    assert "Our BGP session flaps" in texts  # the customer's message is shown
    reply = next(t for t in texts if t.startswith("The limit is reached"))
    assert reply == f"The limit is reached [\\[1\\]]({url}#check-bgp-status)\\[2\\]. It costs \\$0."
    assert "**Sources**" in texts
    assert f"**[1]** [XOps Network Playbook - BGP Prefix Exhaustion › Check BGP Status]({url}#check-bgp-status)" in texts
    assert "**[2]** BGP status (telemetry)" in texts


def test_reviewer_decision_shows_up_in_the_chat_once():
    at = AppTest.from_file(APP, default_timeout=60)
    at.session_state["conversation_id"] = "c-ui"
    at.session_state["messages"] = []
    at.run()
    a = approvals.file("c-ui", 1, "credit", {"customer_id": "ACC-1011", "requester_email": "nina.haddad@meridian-air.com",
                                             "details": "INC-4471"})
    at.run()
    assert "Visible to the customer once approved" in " ".join(c.value for c in at.caption)  # hint for reviewers
    def notices():
        return [i.value for i in at.info if i.value.startswith("Update on")]

    assert notices() == []  # nothing to report while pending
    approvals.decide(a, "edited", reviewer="r", payload={"details": "Approved: $600 credit memo"})
    at.run()
    [notice] = notices()
    assert notice == f"Update on your credit request {a}: **approved**. Approved: \\$600 credit memo"
    at.run()
    assert len(notices()) == 1  # shown once, not repeated on every rerun
