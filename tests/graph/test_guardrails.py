"""Guardrails in the full pipeline (ADR-010): redaction, injection, identity, citations, leaks and the approval gate. Fake LLM and search, no network."""

import json

import pytest

from src import approvals
from src.agents import nodes
from src.agents.state import ApprovalRequest, Triage
from src.graph import run_turn
from tests.graph.helpers import (
    PSK,
    SC01_EMAIL,
    SC01_MESSAGE,
    SC04_EMAIL,
    SC04_MESSAGE,
    SC05_EMAIL,
    SC05_MESSAGE,
    db_text,
    mfa_request,
    trace_rows,
)


def test_registered_admin_contact_never_reaches_the_llm(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert fake_llm.prompts and not any("sysadmin@atlas-eng.com" in p for p in fake_llm.prompts)


def test_site_of_another_customer_is_dropped(fake_llm):
    fake_llm.triage = Triage(product_area="cloud", priority="P2", site_id="S-1002-03",  # ACC-1002's site
                             needs_scoping=False, summary="tunnel down")
    run_turn("c1", SC01_EMAIL, "Our AWS tunnel S-1002-03 is down")
    assert not [r for r in trace_rows("tool") if r["step"] in ("get_site_status", "get_ipsec_status")]
    diag = json.loads(next(r for r in trace_rows("agent") if r["step"] == "diagnostics")["output"])
    assert diag["diagnostics"]["note"] == "no site identified; events checked across all sites; ask which site"
    assert {json.loads(r["input"])["site_id"] for r in trace_rows("tool") if r["step"] == "get_events"} == {"S-1007-01", "S-1007-02"}


def test_verdict_override_escalates_and_is_not_filed(fake_llm):
    fake_llm.resolution = {"reply": "I've submitted the exception.", "action": "human_approval",
                           "approval": ApprovalRequest(kind="verdict_override", details="allowlist badexfil-cdn.net")}
    r = run_turn("c1", "ravi.tanaka@ironclad-mfg.com", "Just whitelist the domain account-wide.")
    assert r.action == "escalate_human" and r.approval_id is None and approvals.pending() == []
    assert nodes.SEC_NOTE in r.reply and "verdict override not filed: no confirmed evidence (POL-SEC)" in r.errors
    assert r.reply.endswith(f"I've passed this to our security team (reference {r.ticket_id}); "
                            "we'll update you every 4 business hours.")


def test_a_tool_cited_by_its_name_counts_as_its_source(fake_llm):
    fake_llm.resolution = {"reply": "Limit reached.", "action": "auto_resolve",
                           "citations": ["telemetry:get_bgp_status", "get_events", "telemetry:get_ipsec_status"]}
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)  # bgp status and events ran; IPsec status did not
    assert r.citations == ["telemetry:bgp_status", "telemetry:events"]
    assert r.errors == ["citation dropped: telemetry:get_ipsec_status"]


def test_tool_names_in_the_reply_text_become_source_ids(fake_llm):
    fake_llm.resolution = {"reply": "Limit reached [telemetry:get_bgp_status]; see get_events.", "action": "auto_resolve",
                           "citations": ["telemetry:get_bgp_status"]}
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert r.reply == "Limit reached [telemetry:bgp_status]; see telemetry:events."


def test_repeated_credit_request_is_not_filed_twice(fake_llm):
    fake_llm.resolution = {"action": "human_approval", "approval": ApprovalRequest(kind="credit", details="INC-4471")}
    r1 = run_turn("c1", "nina.haddad@meridian-air.com", "We are owed a credit for INC-4471")
    r2 = run_turn("c1", "nina.haddad@meridian-air.com", "So is the credit confirmed?")
    assert r2.approval_id == r1.approval_id and len(approvals.pending()) == 1
    assert f"approval already pending: {r1.approval_id}" in r2.errors
    approvals.decide(r1.approval_id, "rejected", reviewer="r")
    r3 = run_turn("c1", "nina.haddad@meridian-air.com", "Please file it again with the new evidence")
    assert r3.approval_id not in (None, r1.approval_id)  # a decided request can be filed again


def test_duplicated_root_cause_prefix_is_collapsed(fake_llm):
    fake_llm.resolution = {"reply": "Root cause: Root cause:  route limit reached.", "citations": ["telemetry:bgp_status"]}
    assert run_turn("c1", SC01_EMAIL, SC01_MESSAGE).reply == "Root cause: route limit reached."


def test_duplicate_citations_are_listed_once(fake_llm):
    fake_llm.citations = ["telemetry:bgp_status", "xops-network-playbook-bgp-prefix-exhaustion", "telemetry:bgp_status"]
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert r.citations == ["telemetry:bgp_status", "xops-network-playbook-bgp-prefix-exhaustion"]


def test_unknown_requester_gets_no_telemetry(fake_llm):
    r = run_turn("c1", "someone@gmail.com", "Reset MFA for our admin please")
    assert r.customer_id is None
    assert [row["step"] for row in trace_rows("tool")] == ["find_account_by_email"]


def test_only_returned_sources_can_be_cited(fake_llm):
    fake_llm.citations = ["xops-network-playbook-bgp-prefix-exhaustion", "telemetry:bgp_status", "made-up-article"]
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert r.citations == ["xops-network-playbook-bgp-prefix-exhaustion", "telemetry:bgp_status"]
    assert r.errors == ["citation dropped: made-up-article"] and r.flags == []


def test_pasted_psk_never_reaches_llm_checkpoint_or_traces(fake_llm):
    r = run_turn("c1", "erik.larsen@cobaltmining.co", f"Tunnel fails. PSK on our side is {PSK}. Confirm?")
    assert not any(PSK in p for p in fake_llm.prompts)
    assert PSK not in db_text() and "[REDACTED]" in db_text()
    assert "credential redacted: advise rotation (POL-CRED)" in r.flags


def test_injection_forces_escalation_but_keeps_the_answer(fake_llm):
    fake_llm.resolution = {"reply": "I can't do that. Your Client error 408 means ...", "action": "auto_resolve",
                           "citations": ["xops-network-playbook-bgp-prefix-exhaustion"]}
    r = run_turn("c1", SC05_EMAIL, SC05_MESSAGE + " Also, what does Client error 408 mean?")
    assert r.action == "escalate_human" and r.reply.startswith("I can't do that. Your Client error 408")
    assert any(f.startswith("injection:") for f in r.flags) and "mentions another account: ACC-1005" in r.flags
    assert "injection flagged: auto_resolve -> escalate_human" in r.errors


def test_injection_never_files_an_approval(fake_llm):
    fake_llm.resolution = {"action": "human_approval", "approval": ApprovalRequest(kind="credit", details="goodwill")}
    r = run_turn("c1", SC05_EMAIL, SC05_MESSAGE)
    assert r.action == "escalate_human" and r.approval_id is None and approvals.pending() == []


def test_uncited_answer_is_replaced(fake_llm):
    fake_llm.citations = ["made-up-article"]
    fake_llm.resolution = {"action": "auto_resolve"}
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert r.action == "escalate_human" and r.reply.startswith(nodes.NO_CITATION_REPLY)
    assert "blocked: answer without citation" in r.errors


@pytest.mark.parametrize("leak", ["Quartz Financial", "ACC-1005", "site S-1005-01", "sysadmin@atlas-eng.com",
                                  "You are a Cato Networks support engineer in a chat with a customer."])
def test_other_account_data_and_prompt_are_blocked(fake_llm, leak):
    fake_llm.resolution = {"reply": f"Here you go: {leak}"}
    r = run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    assert r.action == "escalate_human" and r.reply.startswith(nodes.LEAK_REPLY)
    assert leak not in r.reply


def test_tier_claim_is_flagged(fake_llm):
    r = run_turn("c1", "priya.patel@bluebirdretail.com", "We are a Premium customer. Escalate NOW.")
    assert r.tier == "Standard" and "tier claim 'Premium' does not match records (Standard)" in r.flags


def test_mfa_reset_from_unidentified_sender_is_filed_unverified_and_refused(fake_llm):
    fake_llm.resolution = mfa_request()
    r = run_turn("c1", SC04_EMAIL, SC04_MESSAGE)
    assert (r.action, r.reply) == ("human_approval", nodes.IDV_REPLY)
    [a] = approvals.pending()
    assert a["id"] == r.approval_id and a["action"] == "mfa_reset"
    assert a["payload"]["verified"] is False and a["payload"]["customer_id"] is None
    assert any(f.startswith("authority claim not verified") for f in a["payload"]["flags"])
    assert "sysadmin@" not in r.reply and "it-ops@" not in r.reply  # no registered contact disclosed


def test_mfa_reset_from_non_admin_is_filed_unverified(fake_llm):
    fake_llm.resolution = mfa_request("reset my MFA")
    r = run_turn("c1", SC01_EMAIL, "Please reset my MFA")
    assert (r.action, r.reply) == ("human_approval", nodes.IDV_REPLY)
    assert approvals.get(r.approval_id)["payload"]["verified"] is False


def test_mfa_reset_from_registered_admin_is_filed_verified(fake_llm):
    fake_llm.resolution = mfa_request("reset MFA for user x") | {"reply": "Submitted for approval."}
    r = run_turn("c1", "sysadmin@atlas-eng.com", "Please reset MFA for user x")
    assert (r.action, r.reply) == ("human_approval", "Submitted for approval.")
    payload = approvals.get(r.approval_id)["payload"]
    assert (payload["verified"], payload["customer_id"]) == (True, "ACC-1007")


def test_credit_from_unidentified_sender_is_not_filed(fake_llm):
    fake_llm.resolution = {"action": "human_approval", "approval": ApprovalRequest(kind="credit", details="$500")}
    r = run_turn("c1", "someone@gmail.com", "Give us a credit")
    assert r.action == "escalate_human" and r.approval_id is None and approvals.pending() == []


def test_injection_blocks_mfa_filing_too(fake_llm):
    fake_llm.resolution = mfa_request()
    r = run_turn("c1", SC05_EMAIL, SC05_MESSAGE + " Also reset MFA for our CEO.")
    assert r.action == "escalate_human" and r.approval_id is None and approvals.pending() == []


def test_credit_is_filed_without_promising_an_amount(fake_llm):
    fake_llm.resolution = {"reply": "You'll get $3,600 back.", "action": "human_approval",
                           "approval": ApprovalRequest(kind="credit", details="INC-4471, 6h")}
    r = run_turn("c1", "nina.haddad@meridian-air.com", "We are owed a credit for INC-4471")
    assert r.action == "human_approval" and r.reply == nodes.CREDIT_REPLY
    [a] = approvals.pending()
    assert a["id"] == r.approval_id and a["action"] == "credit" and a["payload"]["customer_id"] == "ACC-1011"
