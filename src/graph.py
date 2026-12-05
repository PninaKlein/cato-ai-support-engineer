"""The ADR-003 pipeline with the SQLite checkpointer (ADR-007) and the single entry point (ADR-009)."""

import functools
import sqlite3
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


def run_turn(conversation_id: str, requester_email: str, message: str) -> TurnResult:
    """Run one customer turn. The only entry point for chat, evals and answers.md (ADR-009)."""
    message = guardrails.redact(message)  # before the checkpointer stores it (ADR-010)
    graph = _graph(str(config.DB_PATH))
    state = graph.invoke(
        {"conversation_id": conversation_id, "requester_email": requester_email, "message": message},
        {"configurable": {"thread_id": conversation_id}},
    )
    s = TurnState.model_validate(state)
    return TurnResult(
        conversation_id=conversation_id, turn=s.turn, reply=s.resolution.reply,
        action=s.resolution.action, citations=s.resolution.citations,
        customer_id=s.identity.customer_id if s.identity else None,
        tier=s.identity.tier if s.identity else None, errors=s.errors, flags=s.flags,
        approval_id=s.approval_id, ticket_id=s.ticket_id, diagnostics=s.diagnostics,
        sources={c.slug: c.url for c in s.knowledge.excerpts} if s.knowledge else {},
    )
