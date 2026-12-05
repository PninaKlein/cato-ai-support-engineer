"""Offline test for the answers.md generator: one question through run_turn() with a fake LLM and search."""

from eval import answers
from src import config, llm, retrieval, storage
from src.agents.state import Resolution, Triage
from src.ingestion.chunk import Chunk
from src.retrieval import Hit, SearchResult
from src.tools import trace_context

HIT = Hit(chunk_id="socket-mtu-and-dtls-tunnels#1", source="kb", slug="socket-mtu-and-dtls-tunnels", section="Overview",
          url="https://knowledge.catonetworks.com/socket-mtu-and-dtls-tunnels", text="MTU 1383", fused_score=0.03,
          rerank_score=6.5)
Q = {"question_id": "Q01", "question": "What is the effective MTU over the DTLS tunnel?", "difficulty": "basic"}


def test_one_question_end_to_end(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "t.sqlite")
    def fake_search(query, k=5, **kw):  # writes a retrieval trace row like the real search
        conversation_id, turn = trace_context.get()
        storage.trace(conversation_id, turn, "search", "retrieval", output={
            "below_threshold": False, "hits": [HIT.model_dump(exclude={"text"})]})
        return SearchResult(hits=[HIT], below_threshold=False)

    monkeypatch.setattr(retrieval, "search", fake_search)
    monkeypatch.setattr(retrieval, "assemble", lambda f, q: [Chunk(**HIT.model_dump(
        include={"chunk_id", "source", "slug", "section", "url", "text"}), updated=None, sha256="h")])
    calls = []

    def fake_run_turn(*a, **k):
        calls.append(a)
        return real_run_turn(*a, **k)

    real_run_turn = answers.run_turn
    monkeypatch.setattr(answers, "run_turn", fake_run_turn)
    monkeypatch.setattr(llm, "call", lambda schema, *a, **k: Triage(
        product_area="connectivity", priority="P4", site_id=None, needs_scoping=False, summary="MTU question")
        if schema is Triage else Resolution(reply="The effective MTU is 1383 bytes.", action="auto_resolve",
                                            citations=["socket-mtu-and-dtls-tunnels"]))
    r = answers.ask(Q)
    assert calls and calls[0][1] == answers.REQUESTER  # same entry point as the chat, as the healthy account
    assert r["citations"] == [{"id": "socket-mtu-and-dtls-tunnels", "sections": ["Overview"],
                               "url": "https://knowledge.catonetworks.com/socket-mtu-and-dtls-tunnels"}]
    assert r["mentions_site_or_ticket"] == [] and r["latency_s"] >= 0
    assert [h["chunk_id"] for h in r["question_hits"]] == ["socket-mtu-and-dtls-tunnels#1"]
    md = answers.render([r])
    for part in ("| `socket-mtu-and-dtls-tunnels#1` | Overview | 6.50 | 0.0300 |", "## Q01 (basic)", "The effective MTU is 1383 bytes.", "**Citations:**", "socket-mtu-and-dtls-tunnels",
                 "**Top retrieved chunks**", "**Latency:**", "**KB snapshot:**", "a healthy account, so answers are KB-only"):
        assert part in md


def test_mentions_catch_site_names_and_ticket_ids():
    own = [s for s in answers.sites().values() if s["customer_id"] == "ACC-1011"]
    assert answers._mentions(f"Your {own[0]['name']} site and TCK-20264209") == [own[0]["name"], "TCK-"]
    assert answers._mentions("The effective MTU is 1383 bytes.") == []
