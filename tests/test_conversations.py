"""Offline tests for recorded conversations: record (fake LLM), export, transcript, replay from the trace alone."""

import json

import pytest

from src import approvals, config, conversations, llm, retrieval, storage
from src.agents.state import ApprovalRequest, Resolution, Triage
from src.retrieval import Hit, SearchResult
from src.tools import trace_context

HIT = Hit(chunk_id="POL-CREDIT#0", source="policy", slug="POL-CREDIT", section="Process", url="data/policies/POL-CREDIT.md",
          text="Credits require human approval.", fused_score=0.03, rerank_score=4.0)


@pytest.fixture
def recorded(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "t.sqlite")
    approvals._graph.cache_clear()

    def fake_search(query, k=5, **kw):
        conversation_id, turn = trace_context.get()
        storage.trace(conversation_id, turn, "search", "retrieval",
                      output={"below_threshold": False, "hits": [HIT.model_dump(exclude={"text"})]})
        return SearchResult(hits=[HIT], below_threshold=False)

    def fake_call(schema, system, user, *, conversation_id, turn, step, history=None):
        storage.trace(conversation_id, turn, step, "llm", input={"system": "s", "user": "u"}, output={"model": "fake"})
        if schema is Triage:
            return Triage(product_area="billing", priority="P3", site_id=None, needs_scoping=False, summary="credit")
        if turn == 1:
            return Resolution(reply="Submitted for review.", action="human_approval", citations=["POL-CREDIT"],
                              approval=ApprovalRequest(kind="credit", details="INC-4471, 6h"))
        return Resolution(reply=f"Still under review (turn {turn}).", action="needs_info", citations=["POL-CREDIT"])

    monkeypatch.setattr(retrieval, "search", fake_search)
    monkeypatch.setattr(retrieval, "assemble", lambda f, q: [])
    monkeypatch.setattr(llm, "call", fake_call)
    conversation_id = conversations.record("SC-03")
    out = conversations.export(conversation_id, tmp_path / "SC-03")
    return [json.loads(line) for line in (out / "trace.jsonl").read_text().splitlines()], out


def test_export_has_every_kind_of_row_and_the_decision(recorded):
    records, _ = recorded
    kinds = {r["kind"] for r in records if r["record"] == "trace"}
    assert kinds == {"agent", "tool", "retrieval", "llm", "reply"}
    [approval] = [r for r in records if r["record"] == "approval"]
    assert approval["status"] == "edited" and approval["executed_at"]
    assert approval["payload"]["details"] == "INC-4471, 6h"
    assert approval["edited_payload"]["details"] == conversations.EDITS["SC-03"][1]
    assert any(r.get("step") == "approval_decision" for r in records)


def test_replay_from_the_file_alone(recorded):
    records, _ = recorded
    text = conversations.replay(records)
    scenario = conversations._scenario("SC-03")
    messages = [scenario["opening_message"]] + [f["customer"] for f in scenario["simulated_customer_followups"]]
    positions = [text.index(f"customer: {m}") for m in messages]
    assert positions == sorted(positions) and text.count("--- turn") == len(messages)
    assert "↳ tool:find_account_by_email" in text and "↳ retrieval:search" in text and "↳ llm:triage" in text
    assert "agent [human_approval]: Submitted for review." in text
    assert text.index("--- reviewer ---") > positions[-1] and "edited by demo-reviewer" in text and "; executed" in text


def test_transcript_sections(recorded):
    _, out = recorded
    md = (out / "transcript.md").read_text()
    for part in ("# Conversation `rec-SC-03`", "## Turn 1", "**Customer:**", "**Agent:** Submitted for review.",
                 "- Approval filed:", "<summary>Steps</summary>", "## Reviewer decision on", "Status: **edited**",
                 "- Edited details:"):
        assert part in md


def test_replay_from_the_database_matches_the_file(recorded):
    records, _ = recorded
    assert conversations.replay(conversations.load("rec-SC-03")) == conversations.replay(records)
