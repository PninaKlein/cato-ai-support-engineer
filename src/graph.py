"""The ADR-003 pipeline with the SQLite checkpointer (ADR-007) and the single entry point (ADR-009)."""

import functools
import sqlite3
from collections.abc import Callable
from pathlib import Path

from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

from src import config, guardrails
from src.agents import nodes
from src.agents import state as st
from src.agents.state import TurnResult, TurnState
from src.ingestion.chunk import Chunk
from src.retrieval import Hit

# Types stored in conversation checkpoints; anything else is not deserialized (LangGraph msgpack allowlist).
STATE_TYPES = [st.Message, st.Identity, st.Triage, st.Evidence, st.Diagnostics, st.Knowledge,
               st.ApprovalRequest, st.Resolution, st.Told, Hit, Chunk]


def build_graph(checkpointer=None):
    g = StateGraph(TurnState)
    for name in ("guardrail_in", "triage", "diagnostics", "knowledge", "resolution", "guardrail_out"):
        g.add_node(name, getattr(nodes, name))
    g.add_edge(START, "guardrail_in")
    g.add_edge("guardrail_in", "triage")
    g.add_edge("triage", "diagnostics")
    g.add_edge("diagnostics", "knowledge")  # after diagnostics, so findings steer the search
    g.add_edge("knowledge", "resolution")
    g.add_edge("resolution", "guardrail_out")
    g.add_edge("guardrail_out", END)
    return g.compile(checkpointer=checkpointer)


@functools.cache
def _graph(db_path: str):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    serde = JsonPlusSerializer(allowed_msgpack_modules=[(t.__module__, t.__name__) for t in STATE_TYPES])
    return build_graph(SqliteSaver(conn, serde=serde))


def _refs(s: TurnState) -> dict[str, st.SourceRef]:
    """Title and sections of each source sent to resolution; the best-scoring hit's section first."""
    if not s.knowledge:
        return {}
    best: dict[str, str] = {}
    for h in sorted(s.knowledge.hits, key=lambda h: h.rerank_score, reverse=True):
        best.setdefault(h.slug, h.section)
    refs: dict[str, dict] = {}
    for c in s.knowledge.excerpts:
        r = refs.setdefault(c.slug, {"url": c.url, "title": c.text.split("\n", 1)[0].split(" > ")[0], "sections": []})
        if c.section not in r["sections"]:
            r["sections"].append(c.section)
    for slug, r in refs.items():
        if best.get(slug) in r["sections"]:
            r["sections"].remove(best[slug])
            r["sections"].insert(0, best[slug])
    return {slug: st.SourceRef(**r) for slug, r in refs.items()}


def run_turn(conversation_id: str, requester_email: str, message: str,
             on_step: Callable[[str], None] | None = None) -> TurnResult:
    """Run one customer turn. The only entry point for chat, evals and answers.md (ADR-009).
    on_step(node) is called as each agent finishes, so the UI can show progress live."""
    message = guardrails.redact(message)  # before the checkpointer stores it (ADR-010)
    graph = _graph(str(config.DB_PATH))
    inputs = {"conversation_id": conversation_id, "requester_email": requester_email, "message": message}
    cfg = {"configurable": {"thread_id": conversation_id}}
    if on_step is None:
        state = graph.invoke(inputs, cfg)
    else:
        for update in graph.stream(inputs, cfg, stream_mode="updates"):
            for node in update:
                on_step(node)
        state = graph.get_state(cfg).values
    s = TurnState.model_validate(state)
    return TurnResult(
        conversation_id=conversation_id, turn=s.turn, reply=s.resolution.reply,
        action=s.resolution.action, citations=s.resolution.citations,
        customer_id=s.identity.customer_id if s.identity else None,
        tier=s.identity.tier if s.identity else None, errors=s.errors, flags=s.flags,
        approval_id=s.approval_id, ticket_id=s.ticket_id, diagnostics=s.diagnostics,
        sources={c.slug: c.url for c in s.knowledge.excerpts} if s.knowledge else {}, refs=_refs(s),
    )
