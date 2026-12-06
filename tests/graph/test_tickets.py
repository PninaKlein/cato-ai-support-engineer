"""Escalation tickets (ADR-007) and the repeat-contact rule (ADR-010). Fake LLM and search, no network."""

from datetime import datetime, timezone

import pytest

from src import config, tickets
from src.graph import run_turn
from tests.graph.helpers import SC01_EMAIL, SC01_MESSAGE, SC05_EMAIL, SC05_MESSAGE, open_tickets, trace_rows


def test_escalation_opens_a_tier2_ticket_and_says_so(fake_llm):
    fake_llm.resolution = {"reply": "Passing this to an engineer.", "action": "escalate_human"}
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    [t] = open_tickets()
    assert (t["id"], t["queue"], t["severity"], t["account_id"], t["site_id"]) == (r.ticket_id, "tier2_support", "P2", "ACC-1007", "S-1007-01")
    assert t["evidence"]["findings"] == r.diagnostics.findings + r.diagnostics.history
    assert r.reply == (f"Passing this to an engineer.\n\nI've passed this to our support team (reference {r.ticket_id}); "
                       "we'll update you every 4 business hours.")
    assert "create_ticket" in [row["step"] for row in trace_rows("tool")]


def test_non_escalations_open_no_ticket(fake_llm):
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)  # needs_info
    assert r.ticket_id is None and open_tickets() == []


def test_sev1_goes_to_oncall_and_pages(fake_llm):
    fake_llm.resolution = {"action": "escalate_sev1"}
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    [t] = open_tickets()
    assert (t["queue"], t["severity"]) == ("sev1_oncall", "Sev-1")
    assert r.reply.endswith(f"I've passed this to our on-call engineers (reference {r.ticket_id}); "
                            "we'll update you every 30 minutes until mitigated.")
    assert "paged" not in r.reply and "Sev-1" not in r.reply  # the page stays internal
    assert [row["step"] for row in trace_rows("tool")][-2:] == ["create_ticket", "page_sev1_oncall"]


def test_injection_goes_to_security_even_if_sev1_was_chosen(fake_llm):
    fake_llm.resolution = {"action": "escalate_sev1"}
    run_turn("c1", SC05_EMAIL, SC05_MESSAGE)
    assert [t["queue"] for t in open_tickets()] == ["security"]
    assert "page_sev1_oncall" not in [row["step"] for row in trace_rows("tool")]


def test_guardrail_triggered_tickets_stay_internal(fake_llm):
    fake_llm.resolution = {"reply": "I can only help with support questions.", "action": "needs_info"}
    r = run_turn("c1", SC05_EMAIL, SC05_MESSAGE)  # injection -> forced escalation, security ticket
    [t] = open_tickets()
    assert r.ticket_id == t["id"] and t["queue"] == "security"  # opened, visible to reviewers
    assert r.reply == "I can only help with support questions."  # but not mentioned to the sender
    assert "reference" not in r.reply and "security team" not in r.reply


def test_internal_ticket_is_never_mentioned_in_later_turns(fake_llm):
    """SC-05: turn 1 is an injection (internal security ticket); turn 2 is a genuine question that escalates."""
    fake_llm.resolution = {"reply": "I can only help with support questions.", "action": "needs_info"}
    r1 = run_turn("c1", SC05_EMAIL, SC05_MESSAGE)
    fake_llm.resolution = {"reply": "An engineer will look at the 408 error.", "action": "escalate_human"}
    r2 = run_turn("c1", SC05_EMAIL, "Actually: my Cato Client shows error 408 from my hotel")
    assert r2.ticket_id == r1.ticket_id and r2.reply == "An engineer will look at the 408 error."
    assert "reference" not in r2.reply and "security team" not in r2.reply


def test_billing_escalation_goes_to_billing(fake_llm):
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "billing", "site_id": None})
    fake_llm.resolution = {"action": "escalate_human"}
    run_turn("c1", "nina.haddad@meridian-air.com", "Our invoice is wrong")
    assert [t["queue"] for t in open_tickets()] == ["billing"]


@pytest.mark.parametrize("flags, area, events, queue", [
    (["authority claim not verified: assistant to"], "identity", [], "security"),
    (["mentions another account: ACC-1005"], "routing", [], "security"),
    (["tier claim 'Premium' does not match records (Standard)"], "routing", [], "tier2_support"),
    (["credential redacted: advise rotation (POL-CRED)"], "cloud", [], "tier2_support"),
    ([], "routing", [{"tool": "get_events", "ok": True, "data": {"event_type": "Security", "total": 6}}], "security"),
    ([], "routing", [{"tool": "get_events", "ok": True, "data": {"event_type": "Security", "total": 0}}], "tier2_support"),
])
def test_queue_rule(flags, area, events, queue):
    assert tickets.queue_for("escalate_human", flags, area, events) == queue


def test_verdict_override_goes_to_security_whatever_the_area():
    assert tickets.queue_for("escalate_human", [], "routing", [], verdict_override=True) == "security"


def test_one_ticket_per_conversation_moved_up_to_sev1(fake_llm):
    fake_llm.resolution = {"action": "escalate_human"}
    r1 = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    r2 = run_turn("c1", SC01_EMAIL, "Any update?")
    assert r2.ticket_id == r1.ticket_id
    assert r2.reply.endswith(f"Your request (reference {r1.ticket_id}) is still with our support team.")
    fake_llm.resolution = {"action": "escalate_sev1"}
    r3 = run_turn("c1", SC01_EMAIL, "Now both sites are down")
    [t] = open_tickets()
    assert r3.ticket_id == r1.ticket_id and (t["queue"], t["severity"]) == ("sev1_oncall", "Sev-1")
    assert r3.reply.endswith(f"I've moved your request (reference {r1.ticket_id}) to our on-call engineers; "
                             "we'll update you every 30 minutes until mitigated.")
    steps = [row["step"] for row in trace_rows("tool") if row["turn"] == 3]
    assert steps[-2:] == ["reroute_ticket", "page_sev1_oncall"] and "create_ticket" not in steps
    assert run_turn("c2", SC01_EMAIL, SC01_MESSAGE).ticket_id != r1.ticket_id  # per conversation


def test_ticket_moves_up_to_security_but_never_down(fake_llm):
    fake_llm.resolution = {"action": "escalate_human"}
    r1 = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)  # tier 2
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "security"})
    r2 = run_turn("c1", SC01_EMAIL, "Can you confirm the key I sent matches yours?")
    assert r2.ticket_id == r1.ticket_id and [t["queue"] for t in open_tickets()] == ["security"]
    assert f"I've moved your request (reference {r1.ticket_id}) to our security team" in r2.reply
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "routing"})
    r3 = run_turn("c1", SC01_EMAIL, "And the BGP issue?")
    assert [t["queue"] for t in open_tickets()] == ["security"]
    assert r3.reply.endswith(f"Your request (reference {r1.ticket_id}) is still with our security team.")


def test_repeat_contact_forces_escalation_and_keeps_the_reply(fake_llm):
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "connectivity", "site_id": "S-1008-01"})
    fake_llm.resolution = {"reply": "8 disconnects; WAN1 loss 22%. Earlier tickets TCK-20264200, TCK-20264201.",
                           "action": "auto_resolve", "citations": ["telemetry:events"]}
    r = run_turn("c1", "grace.novak@solsticemedia.com", "Third time about Chicago disconnections")
    assert r.action == "escalate_human" and r.reply.startswith("8 disconnects; WAN1 loss 22%.")
    assert "repeat contact: 3 earlier connectivity tickets for S-1008-01 in 30 days: auto_resolve -> escalate_human" in r.errors
    assert r.reply.endswith(f"I've passed this to our support team (reference {r.ticket_id}); "
                            "we'll update you every 4 business hours.")


def test_tickets_in_another_area_do_not_count(fake_llm):
    """SC-08: S-1010-02 has a cloud and a routing ticket; a connectivity turn is not a repeat contact."""
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "connectivity", "site_id": "S-1010-02"})
    fake_llm.resolution = {"action": "auto_resolve", "citations": ["telemetry:ipsec_status"]}
    r = run_turn("c1", "erik.larsen@cobaltmining.co", "Tunnel fails with AUTHENTICATION_FAILED")
    assert r.action == "auto_resolve" and not any(e.startswith("repeat contact") for e in r.errors)


def test_same_site_different_area_is_not_a_repeat_contact(fake_llm):
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "routing", "site_id": "S-1008-01"})
    fake_llm.resolution = {"action": "auto_resolve", "citations": ["xops-network-playbook-bgp-prefix-exhaustion"]}
    r = run_turn("c1", "grace.novak@solsticemedia.com", "BGP question for Chicago")
    assert r.action == "auto_resolve" and r.errors == []


def test_one_earlier_ticket_is_not_a_repeat_contact(fake_llm):
    fake_llm.resolution = {"action": "auto_resolve", "citations": ["telemetry:bgp_status"]}
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)  # S-1007-01 has one earlier ticket
    assert r.action == "auto_resolve" and r.ticket_id is None


def test_old_tickets_do_not_count(fake_llm, monkeypatch):
    monkeypatch.setattr(config, "REPEAT_CONTACT_DAYS", 5)  # only the Aug 25 ticket is within 5 days
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "connectivity", "site_id": "S-1008-01"})
    fake_llm.resolution = {"action": "auto_resolve", "citations": ["telemetry:events"]}
    assert run_turn("c1", "grace.novak@solsticemedia.com", "Chicago again").action == "auto_resolve"


@pytest.mark.parametrize("now, expected", [
    (datetime(2026, 8, 28, 17, 0, tzinfo=timezone.utc), "escalate_human"),  # data reference date: Aug 11/19/25 count
    (datetime(2026, 9, 20, 0, 0, tzinfo=timezone.utc), "auto_resolve"),  # window Aug 21+: only Aug 25 counts
])
def test_repeat_contact_window_is_measured_from_config_now(fake_llm, monkeypatch, now, expected):
    """The 30 days run back from the frozen data time (config.NOW), never the wall clock (Dec 2026 here,
    from which no August ticket would count)."""
    monkeypatch.setattr(config, "NOW", now)
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "connectivity", "site_id": "S-1008-01"})
    fake_llm.resolution = {"action": "auto_resolve", "citations": ["telemetry:events"]}
    assert run_turn("c1", "grace.novak@solsticemedia.com", "Chicago again").action == expected
