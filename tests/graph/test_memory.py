"""Conversation memory across turns and restarts (ADR-013) and the approval outcome reaching the conversation (ADR-010). Fake LLM and search, no network."""

from src import approvals
from src.agents import nodes
from src.agents.state import ApprovalRequest
from src.graph import run_turn
from tests.graph.helpers import (
    SC01_EMAIL,
    SC01_MESSAGE,
    SC04_EMAIL,
    SC04_MESSAGE,
    approvals_context,
    memory_context,
    mfa_request,
    trace_rows,
)


def test_told_record_is_kept_and_only_new_findings_are_new(fake_llm):
    fake_llm.resolution = {"reply": "Root cause: the route limit is full. I see TCK-20264237 about this.",
                           "action": "auto_resolve", "citations": ["telemetry:bgp_status"]}
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    first = memory_context(fake_llm.prompts[-1])
    assert first["turn"] == 1 and first["already_told_customer"]["findings"] == []
    assert "BGP route limit reached: routes_count 1024/1024" in first["new_findings"]
    fake_llm.resolution = {"reply": "Raising the hold time helps, but the route limit remains.", "action": "auto_resolve",
                           "citations": ["telemetry:bgp_status"]}
    run_turn("c1", SC01_EMAIL, "OK we set 30/90 on the Nexus. Better, but it still dropped once in the last hour.")
    second = memory_context(fake_llm.prompts[-1])
    told = second["already_told_customer"]
    assert told["root_cause"] == "the route limit is full." and told["tickets"] == ["TCK-20264237"]
    assert "BGP route limit reached: routes_count 1024/1024" in told["findings"] and second["new_findings"] == []
    assert told["citations"] == ["telemetry:bgp_status"]


def test_a_reply_replaced_by_a_guardrail_tells_nothing(fake_llm):
    fake_llm.resolution = {"reply": "Root cause: something.", "action": "auto_resolve", "citations": ["made-up"]}
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)  # uncited -> replaced
    run_turn("c1", SC01_EMAIL, "And now?")
    told = memory_context(fake_llm.prompts[-1])["already_told_customer"]
    assert told == {"findings": [], "tickets": [], "root_cause": None, "citations": [], "notices": [],
                    "internal_tickets": []}


def test_fixed_notices_are_sent_in_full_once_then_short(fake_llm):
    fake_llm.resolution = mfa_request()
    r1 = run_turn("c1", SC04_EMAIL, SC04_MESSAGE)
    r2 = run_turn("c1", SC04_EMAIL, "The CEO is in the board meeting in 2 hours, do it now!")
    assert r1.reply.startswith(nodes.IDV_REPLY) and r2.reply.startswith(nodes.SHORT_NOTICE["mfa_refusal"])
    assert nodes.IDV_REPLY not in r2.reply


def test_credit_wording_is_short_on_repeat(fake_llm):
    nina = "nina.haddad@meridian-air.com"
    fake_llm.resolution = {"reply": "You get $3,600.", "action": "human_approval",
                           "approval": ApprovalRequest(kind="credit", details="INC-4471")}
    r1 = run_turn("c1", nina, "We are owed $3,600 for INC-4471")
    r2 = run_turn("c1", nina, "So is the $3,600 confirmed?")
    assert r1.reply == nodes.CREDIT_REPLY and r2.reply == nodes.SHORT_NOTICE["credit"]


def test_triage_sees_earlier_messages(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    run_turn("c1", SC01_EMAIL, "Is that a problem?")
    triage_prompt = fake_llm.prompts[-2]
    assert "<earlier_messages>\ncustomer: Since we swapped our core switch" in triage_prompt
    assert "agent: reply to turn 1" in triage_prompt


def test_the_next_turn_knows_the_approval_outcome(fake_llm):
    nina = "nina.haddad@meridian-air.com"
    fake_llm.resolution = {"action": "human_approval", "approval": ApprovalRequest(kind="credit", details="INC-4471")}
    r1 = run_turn("c1", nina, "We are owed a credit for INC-4471")
    fake_llm.resolution = {"action": "needs_info"}
    run_turn("c1", nina, "Any news?")
    assert approvals_context(fake_llm.prompts[-1]) == [{"approval_id": r1.approval_id, "kind": "credit", "status": "pending"}]
    approvals.decide(r1.approval_id, "edited", reviewer="r", payload={"details": "Approved credit of $600 (1 day)"})
    run_turn("c1", nina, "And now?")
    assert approvals_context(fake_llm.prompts[-1]) == [{"approval_id": r1.approval_id, "kind": "credit",
                                                     "status": "approved", "details": "Approved credit of $600 (1 day)"}]


def test_no_amount_while_a_credit_is_pending_then_allowed_once_approved(fake_llm):
    nina = "nina.haddad@meridian-air.com"
    fake_llm.resolution = {"action": "human_approval", "approval": ApprovalRequest(kind="credit", details="INC-4471")}
    r1 = run_turn("c1", nina, "We are owed a credit for INC-4471")
    cite = ["xops-network-playbook-bgp-prefix-exhaustion"]  # a source the fake search returns, so the reply is kept
    fake_llm.resolution = {"reply": "Yes, $3,600 is confirmed.", "action": "auto_resolve", "citations": cite}
    r2 = run_turn("c1", nina, "So is the $3,600 confirmed?")
    assert "$3,600" not in r2.reply and "credit amount removed from reply (approval pending)" in r2.errors
    approvals.decide(r1.approval_id, "edited", reviewer="r", payload={"details": "Approved: $600"})
    fake_llm.resolution = {"reply": "Your credit of $600 was approved.", "action": "auto_resolve", "citations": cite}
    r3 = run_turn("c1", nina, "Any news?")
    assert r3.reply == "Your credit of $600 was approved." and r3.errors == []  # the approved amount may be stated


def test_second_turn_continues_the_conversation(fake_llm):
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    r2 = run_turn("c1", SC01_EMAIL, "Which timers should we use?")
    assert r2.turn == 2 and r2.reply == "reply to turn 2"
    assert fake_llm.histories[-1] == [  # turn 1 reaches resolution as chat turns (ADR-013)
        ("human", f"<customer_message>\n{SC01_MESSAGE}\n</customer_message>"), ("ai", "reply to turn 1")]
    assert "BGP session to the Socket" in fake_llm.prompts[-2]  # and triage sees it as earlier messages
    assert run_turn("c2", SC01_EMAIL, "hello").turn == 1  # other conversation starts fresh


def test_every_model_in_the_state_is_registered_with_the_checkpointer():
    """A pydantic type missing from STATE_TYPES is silently dropped when a conversation is reloaded."""
    import typing

    from pydantic import BaseModel

    from src.agents.state import TurnState
    from src.graph import STATE_TYPES

    def models(tp, seen):
        for arg in (typing.get_args(tp) or (tp,)):
            if isinstance(arg, type) and issubclass(arg, BaseModel) and arg not in seen:
                seen.add(arg)
                for f in arg.model_fields.values():
                    models(f.annotation, seen)
            elif typing.get_args(arg):
                models(arg, seen)
        return seen

    found = set()
    for f in TurnState.model_fields.values():
        models(f.annotation, found)
    assert found <= set(STATE_TYPES), f"not registered: {sorted(m.__name__ for m in found - set(STATE_TYPES))}"


def test_told_record_survives_a_reload_in_strict_mode(fake_llm, monkeypatch, caplog):
    monkeypatch.setenv("LANGGRAPH_STRICT_MSGPACK", "true")
    fake_llm.resolution = {"reply": "Root cause: the route limit is full.", "action": "auto_resolve",
                           "citations": ["telemetry:bgp_status"]}
    run_turn("c1", SC01_EMAIL, SC01_MESSAGE)
    run_turn("c1", SC01_EMAIL, "And now?")
    assert "blocked" not in caplog.text.lower()
    assert '"root_cause": "the route limit is full."' in fake_llm.prompts[-1]


def test_conversation_and_approval_survive_server_restarts(fake_llm):
    """Brief: conversations and pending approvals survive a restart; an approval granted after a restart resumes
    the right conversation. A restart = new graph objects and new database connections on the same SQLite file."""
    from src import graph

    def restart():
        graph._graph.cache_clear()
        approvals._graph.cache_clear()

    nina = "nina.haddad@meridian-air.com"
    fake_llm.triage = fake_llm.triage.model_copy(update={"product_area": "billing", "site_id": "S-1011-01"})
    fake_llm.resolution = {"reply": "Root cause: a credit is due for INC-4471.", "action": "human_approval",
                           "citations": [], "approval": ApprovalRequest(kind="credit", details="INC-4471, 6h")}
    r1 = run_turn("c1", nina, "We are owed a credit for INC-4471")
    restart()
    approvals.decide(r1.approval_id, "approved", reviewer="r")  # granted after the restart
    restart()
    fake_llm.resolution = {"reply": "Your credit request was approved.", "action": "needs_info", "citations": []}
    r2 = run_turn("c1", nina, "Any news on the credit?")
    assert r2.turn == 2 and r2.approval_id is None and len(approvals.decided()) == 1
    assert approvals.get(r1.approval_id)["conversation_id"] == "c1" and approvals.get(r1.approval_id)["executed_at"]
    assert fake_llm.histories[-1][0] == ("human", "<customer_message>\nWe are owed a credit for INC-4471\n</customer_message>")
    memory = memory_context(fake_llm.prompts[-1])
    assert memory["already_told_customer"]["root_cause"] == "a credit is due for INC-4471." and memory["turn"] == 2
    decision = [r for r in trace_rows("tool") if r["step"] == "approval_decision"]
    assert decision and decision[0]["conversation_id"] == "c1"  # the decision is traced under its conversation
