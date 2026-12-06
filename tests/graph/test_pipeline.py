"""The pipeline end to end: node order, routing, site and area rules, findings, retrieval context, failure modes and the UI-facing result. Fake LLM and search, no network."""

import json

import pytest

from src import config, retrieval, tickets
from src.graph import run_turn
from src.ingestion.chunk import Chunk
from src.retrieval import SearchResult
from src.steps import turn_steps
from tests.graph.helpers import SC01_EMAIL, SC01_MESSAGE, SC05_EMAIL, site_tool_calls, tool_steps, trace_rows


def test_pipeline_runs_all_nodes_in_order(fake_llm):
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert (r.turn, r.reply, r.action, r.customer_id, r.errors) == (1, "reply to turn 1", "needs_info", "ACC-1007", [])
    steps = [row["step"] for row in trace_rows() if row["kind"] in ("agent", "reply")]
    assert steps == ["guardrail_in", "triage", "diagnostics", "knowledge", "resolution", "guardrail_out"]
    reply = trace_rows("reply")[0]
    assert reply["step"] == "guardrail_out"
    assert json.loads(reply["output"])["history"] == [{"role": "agent", "text": "reply to turn 1"}]


def test_routing_calls_bgp_tools_for_the_triaged_site(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    tool_rows = [r for r in trace_rows("tool") if r["step"] not in ("find_account_by_email", "list_sites", "get_ticket_history")]
    assert [r["step"] for r in tool_rows] == ["get_site_status", "get_bgp_status", "get_events"]
    assert "get_ticket_history" in [r["step"] for r in trace_rows("tool")]
    assert all(json.loads(r["input"])["site_id"] == "S-1007-01" for r in tool_rows)
    assert all((r["conversation_id"], r["turn"]) == ("c1", 1) for r in tool_rows)
    diag = json.loads(next(r for r in trace_rows("agent") if r["step"] == "diagnostics")["output"])
    bgp = next(e for e in diag["diagnostics"]["evidence"] if e["tool"] == "get_bgp_status")
    assert bgp["data"]["neighbors"][0]["routes_count"] == 1024


def test_turn_2_without_a_site_reuses_the_previous_turns_site(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)  # triage names S-1007-01
    fake_llm.triage = fake_llm.triage.model_copy(update={"site_id": None, "summary": "1,100 prefixes a problem?"})
    run_turn("c1", SC01_EMAIL, "We advertise around 1,100 prefixes. Is that a problem?")
    assert site_tool_calls(2) == {"S-1007-01"}
    triage = json.loads([r for r in trace_rows("agent") if r["step"] == "triage"][-1]["output"])
    assert (triage["site_id"], triage["site_source"]) == ("S-1007-01", "previous_turn")


def test_a_site_named_in_the_new_message_wins(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    fake_llm.triage = fake_llm.triage.model_copy(update={"site_id": "S-1007-02"})
    run_turn("c1", SC01_EMAIL, "And our second office?")
    assert site_tool_calls(2) == {"S-1007-02"}


def test_single_site_account_defaults_to_its_site(fake_llm):
    fake_llm.triage = fake_llm.triage.model_copy(update={"site_id": None})
    run_turn("c1", "hana.iyer@verdantfoods.com", "Our BGP session keeps dropping")
    assert site_tool_calls(1) == {"S-1006-01"}


def test_ipsec_site_gets_ipsec_status(fake_llm):
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "connectivity", "site_id": "S-1010-02"})
    run_turn("c1", "erik.larsen@cobaltmining.co", "Our new connection to the DC fails")
    assert "get_ipsec_status" in tool_steps()


def test_ipsec_words_on_a_socket_site_get_ipsec_status(fake_llm):
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "connectivity"})
    run_turn("c1", SC01_EMAIL, "Phase 2 keeps failing on our tunnel")
    assert "get_ipsec_status" in tool_steps()


def test_no_ipsec_status_without_cause(fake_llm):
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "connectivity"})
    run_turn("c1", SC01_EMAIL, "Internet is slow at Austin")
    assert "get_ipsec_status" not in tool_steps()


def test_ticket_history_is_checked_without_bodies(fake_llm):
    run_turn("c1", "grace.novak@solsticemedia.com", "Chicago disconnects again")
    diag = json.loads(next(r for r in trace_rows("agent") if r["step"] == "diagnostics")["output"])["diagnostics"]
    tickets = next(e for e in diag["evidence"] if e["tool"] == "get_ticket_history")["data"]["tickets"]
    assert len(tickets) >= 3 and all("body" not in t for t in tickets)


def test_security_events_across_sites_when_no_site(fake_llm):
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "security", "site_id": None})
    run_turn("c1", "ravi.tanaka@ironclad-mfg.com", "Whitelist badexfil-cdn.net")
    calls = [json.loads(r["input"]) for r in trace_rows("tool") if r["step"] == "get_events"]
    assert {c["site_id"] for c in calls} == {"S-1004-01", "S-1004-02"} and {c["event_type"] for c in calls} == {"Security"}


def test_resolution_prompt_is_capped_and_dropped_excerpts_cannot_be_cited(fake_llm, monkeypatch):
    big = [Chunk(chunk_id=f"big-{i}#0", source="kb", slug=f"big-{i}", section="s", url="u", text="x" * 5000,
                 updated=None, sha256="h") for i in range(5)]
    monkeypatch.setattr(retrieval, "assemble", lambda f, q: big)
    fake_llm.citations = ["big-0", "big-4"]
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    resolution_prompt = fake_llm.prompts[-1]
    assert len(resolution_prompt) <= config.RESOLUTION_MAX_CHARS and "big-0" in resolution_prompt
    assert r.citations == ["big-0"] and "citation dropped: big-4" in r.errors


def test_generic_follow_up_keeps_the_billing_area_and_queue(fake_llm):
    nina = "nina.haddad@meridian-air.com"
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "billing", "site_id": None})
    run_turn("c1", nina, "We are owed a credit for INC-4471")
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "other"})
    fake_llm.resolution = {"action": "escalate_human"}
    run_turn("c1", nina, "Fine. When exactly will I hear back?")  # SC-03 turn 3
    assert [t["queue"] for t in tickets.open_tickets()] == ["billing"]
    triage = json.loads([r for r in trace_rows("agent") if r["step"] == "triage"][-1]["output"])
    assert (triage["triage"]["product_area"], triage["area_source"]) == ("billing", "previous_turn")


def test_follow_up_drifting_to_another_network_area_keeps_the_area(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)  # routing, S-1007-01
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "connectivity", "site_id": None})
    run_turn("c1", SC01_EMAIL, "OK we set 30/90 on the Nexus. Better, but it still dropped once in the last hour.")
    triage = json.loads([r for r in trace_rows("agent") if r["step"] == "triage"][-1]["output"])
    assert (triage["triage"]["product_area"], triage["area_source"]) == ("routing", "previous_turn")
    assert "get_bgp_status" in [r["step"] for r in trace_rows("tool") if r["turn"] == 2]


def test_naming_a_site_starts_a_new_topic(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)  # routing
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "connectivity", "site_id": "S-1007-02"})
    run_turn("c1", SC01_EMAIL, "Our second office is slow")
    triage = json.loads([r for r in trace_rows("agent") if r["step"] == "triage"][-1]["output"])
    assert (triage["triage"]["product_area"], triage["area_source"]) == ("connectivity", "message")


def test_a_specific_new_area_is_not_overridden(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)  # routing
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "security"})
    run_turn("c1", SC01_EMAIL, "Also, a domain is blocked as malware")
    triage = json.loads([r for r in trace_rows("agent") if r["step"] == "triage"][-1]["output"])
    assert (triage["triage"]["product_area"], triage["area_source"]) == ("security", "message")


def test_sc06_findings_and_ticket_history(fake_llm):
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "connectivity", "site_id": "S-1008-01"})
    r = run_turn("c1", "grace.novak@solsticemedia.com", "Third time about Chicago disconnections")
    f = r.diagnostics.findings
    assert "8 disconnects between 2026-08-27T16:53:00Z and 2026-08-28T13:53:00Z at site S-1008-01" in f
    assert "Last-mile quality alert at site S-1008-01: Upstream packet loss 22% on WAN1 (ISP: Comcast Business)" in f
    assert any(x.startswith("WAN1 packet loss avg") for x in f)
    [h] = r.diagnostics.history
    assert h.startswith("3 earlier tickets for this site: TCK-20264200 (2026-08-11, closed") and "TCK-20264201 (2026-08-19" in h
    assert not any("earlier tickets" in q for q, _ in retrieval.search.queries)  # history is not a KB query


def test_client_diagnostics_give_a_finding(fake_llm):
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "remote_access", "site_id": None})
    r = run_turn("c1", SC05_EMAIL, "My Cato Client shows error 408 from my hotel")
    assert r.diagnostics.findings == [
        "Cato Client error TUNNEL_TIMEOUT (408) on network HotelWifi: captive portal detected, UDP 443 unreachable, "
        "TCP 443 unreachable"]


def test_security_blocks_are_listed_and_pol_sec_is_in_the_context(fake_llm):
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "security", "site_id": "S-1004-01"})
    r = run_turn("c1", "ravi.tanaka@ironclad-mfg.com", "Whitelist badexfil-cdn.net")
    [blocks] = [x for x in r.diagnostics.findings if "blocks" in x]
    assert blocks.startswith("6 Anti Malware blocks (verdict C2) from 10.4.1.20 to badexfil-cdn.net at site S-1004-01")
    assert "2026-08-28T13:45:00Z" in blocks
    assert '"id": "POL-SEC"' in fake_llm.prompts[-1]


def test_redacted_credential_puts_pol_cred_in_the_context(fake_llm):
    run_turn("c1", "erik.larsen@cobaltmining.co", "Tunnel fails. PSK on our side is Fg7!qwe-DC-2026-tunnel. Confirm?")
    prompt = fake_llm.prompts[-1]
    assert '"id": "POL-CRED"' in prompt and '"id": "POL-SEC"' not in prompt


def test_pinned_policy_moves_to_the_front_even_when_already_retrieved(fake_llm, monkeypatch):
    """SC-08: POL-CRED was a search hit behind a long finding article, and the prompt cap trimmed it."""
    long = [Chunk(chunk_id=f"long-{i}#0", source="kb", slug=f"long-{i}", section="s", url="u", text="x" * 6000,
                  updated=None, sha256="h") for i in range(4)]
    hit = Chunk(chunk_id="POL-CRED#0", source="policy", slug="POL-CRED", section="s", url="data/policies/POL-CRED.md",
                text="POL-CRED search hit", updated=None, sha256="h")
    monkeypatch.setattr(retrieval, "assemble", lambda f, q: long + [hit])
    run_turn("c1", "erik.larsen@cobaltmining.co", "Tunnel fails. PSK on our side is Fg7!qwe-DC-2026-tunnel. Confirm?")
    prompt = fake_llm.prompts[-1]
    assert '"id": "POL-CRED"' in prompt and prompt.index('"id": "POL-CRED"') < prompt.index('"id": "long-0"')
    assert prompt.count("POL-CRED text") == 1 and "POL-CRED search hit" not in prompt  # one copy, the pinned one


def test_no_pol_sec_without_a_security_signal(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert '"id": "POL-SEC"' not in fake_llm.prompts[-1]


def test_ticket_history_reaches_resolution_only_for_site_or_account_questions(fake_llm):
    maya = "maya.chen@meridian-air.com"  # ACC-1011: two sites, open tickets
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "connectivity", "site_id": None})
    run_turn("c1", maya, "What is the effective MTU over the DTLS tunnel?")
    assert "TCK-" not in fake_llm.prompts[-1]  # general product question
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "billing"})
    run_turn("c2", maya, "Where is our credit request?")
    assert "TCK-20264209" in fake_llm.prompts[-1]  # account question
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "connectivity", "site_id": "S-1008-01"})
    run_turn("c3", "grace.novak@solsticemedia.com", "Chicago drops again")
    assert "TCK-20264200" in fake_llm.prompts[-1]  # site resolved


def test_knowledge_hits_reach_resolution(fake_llm, fake_search):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert fake_search.queries == [
        (f"{SC01_MESSAGE}\nBGP flap at Austin", "BGP flap at Austin"),  # A: the question
        ("BGP route limit reached: routes_count 1024/1024", None),  # B: one per telemetry finding
        ("BGP session flapped 11 times in 24h, last error Hold Timer Expired", None),
    ]
    assert '"id": "xops-network-playbook-bgp-prefix-exhaustion"' in fake_llm.prompts[-1]


def test_turn_result_and_steps_for_the_ui(fake_llm):
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert r.sources == {"xops-network-playbook-bgp-prefix-exhaustion": "u"}
    assert "BGP route limit reached: routes_count 1024/1024" in r.diagnostics.findings
    nodes = turn_steps("c1", 1)
    assert [n["step"] for n in nodes] == ["guardrail_in", "triage", "diagnostics", "knowledge", "resolution", "guardrail_out"]
    assert [s["step"] for s in nodes[2]["sub"]] == ["get_ticket_history", "get_site_status", "get_bgp_status", "get_events"]
    steps = {s["step"]: s["detail"] for s in nodes}
    assert steps["guardrail_in"] == "account ACC-1007 Standard; flags: none"
    assert steps["triage"].startswith("routing · P2 · site S-1007-01 (message)")
    assert steps["knowledge"] == "ok; chunks: xops-network-playbook-bgp-prefix-exhaustion#2"
    assert steps["guardrail_out"] == "action needs_info; issues: none"


def test_on_step_reports_each_agent_in_order_and_returns_the_same_result(fake_llm):
    seen = []
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE, on_step=seen.append)
    assert seen == ["guardrail_in", "triage", "diagnostics", "knowledge", "resolution", "guardrail_out"]
    assert (r.turn, r.reply, r.action) == (1, "reply to turn 1", "needs_info")
    assert run_turn("c1", SC01_EMAIL, "next").turn == 2  # the streamed turn was saved like an invoked one


def test_refs_give_title_and_the_best_hit_section_first(fake_llm, monkeypatch):
    slug = "xops-network-playbook-bgp-prefix-exhaustion"
    chunks = [Chunk(chunk_id=f"{slug}#{i}", source="kb", slug=slug, section=s, url="https://kb/x", updated=None,
                    sha256="h", text=f"XOps Network Playbook - BGP Prefix Exhaustion > {s}\n\nbody")
              for i, s in enumerate(["Overview", "Symptoms", "Check BGP Status"])]
    monkeypatch.setattr(retrieval, "assemble", lambda f, q: chunks)
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)  # the fake search's best hit is the "Symptoms" chunk
    ref = r.refs[slug]
    assert ref.title == "XOps Network Playbook - BGP Prefix Exhaustion" and ref.url == "https://kb/x"
    assert ref.sections == ["Symptoms", "Overview", "Check BGP Status"]


def test_below_threshold_reaches_resolution(fake_llm, fake_search):
    fake_search.result = SearchResult(hits=[], below_threshold=True)
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert '"status": "below_threshold"' in fake_llm.prompts[-1]


def test_search_failure_is_reported(fake_llm, monkeypatch):
    monkeypatch.setattr(retrieval, "search", lambda q, **kw: (_ for _ in ()).throw(RuntimeError("no index")))
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert r.errors == ["knowledge: RuntimeError"] and r.reply == "reply to turn 1"


def test_triage_failure_falls_back_to_a_safe_default(fake_llm):
    fake_llm.fail = {"triage"}
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    triage = json.loads(next(row for row in trace_rows("agent") if row["step"] == "triage")["output"])["triage"]
    assert (triage["product_area"], triage["priority"], triage["needs_scoping"]) == ("other", "P3", True)
    assert "triage: RuntimeError" in r.errors and r.reply == "reply to turn 1"  # resolution still answers


def test_llm_failure_degrades_to_escalation(fake_llm):
    fake_llm.fail = {"resolution"}
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert r.action == "escalate_human" and r.errors == ["resolution: RuntimeError"]


@pytest.mark.llm
def test_sc01_live():
    r = run_turn("live-sc01", SC01_EMAIL, SC01_MESSAGE)
    assert r.reply and r.action in ("auto_resolve", "needs_info", "human_approval", "escalate_sev1", "escalate_human")
    assert r.customer_id == "ACC-1007" and r.errors == []
