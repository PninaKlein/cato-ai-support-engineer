"""Approval-gated actions (ADR-003, ADR-007, ADR-010): one small graph per request, waiting in interrupt().

Execution is simulated: approving only records executed_at on the approvals row.
"""

import functools
import json
import sqlite3
import uuid
from pathlib import Path
from typing import Literal, TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from src import config, storage

Decision = Literal["approved", "edited", "rejected"]


class ApprovalState(TypedDict, total=False):
    approval_id: str
    decision: dict


def _wait(state: ApprovalState) -> dict:
    return {"decision": interrupt({"approval_id": state["approval_id"]})}


def _apply(state: ApprovalState) -> dict:
    d, approval_id = state["decision"], state["approval_id"]
    conn = storage.connect()
    try:
        with conn:
            conn.execute(
                "UPDATE approvals SET status = ?, reviewer = ?, note = ?, decided_at = ?, edited_payload = ?"
                " WHERE id = ?",
                (d["status"], d["reviewer"], d.get("note"), storage.data_now(),
                 json.dumps(d["payload"]) if d.get("payload") else None, approval_id),
            )
    finally:
        conn.close()
    if d["status"] != "rejected":
        execute(approval_id)
    row = get(approval_id)  # traced under the conversation that filed it, so a replay shows the decision
    storage.trace(row["conversation_id"], row["turn"], "approval_decision", "tool",
                  input={"approval_id": approval_id},
                  output={"approval_id": approval_id, "status": d["status"], "reviewer": d["reviewer"],
                          "note": d.get("note"), "edited_payload": row["edited_payload"], "executed_at": row["executed_at"]})
    return {}


def build_graph(checkpointer=None):
    g = StateGraph(ApprovalState)
    g.add_node("wait", _wait)
    g.add_node("apply", _apply)
    g.add_edge(START, "wait")
    g.add_edge("wait", "apply")
    g.add_edge("apply", END)
    return g.compile(checkpointer=checkpointer)


@functools.cache
def _graph(db_path: str):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    return build_graph(SqliteSaver(sqlite3.connect(db_path, check_same_thread=False)))


def _thread(approval_id: str) -> dict:
    return {"configurable": {"thread_id": approval_id}}


def get(approval_id: str) -> dict | None:
    conn = storage.connect()
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute("SELECT * FROM approvals WHERE id = ?", (approval_id,)).fetchone()
    finally:
        conn.close()
    if row is None:
        return None
    edited = row["edited_payload"]
    return dict(row) | {"payload": json.loads(row["payload"]), "edited_payload": json.loads(edited) if edited else None}


def _ids(where: str, limit: int = 100) -> list[str]:
    conn = storage.connect()
    try:
        return [r[0] for r in conn.execute(f"SELECT id FROM approvals WHERE {where} LIMIT ?", (limit,))]
    finally:
        conn.close()


def pending() -> list[dict]:
    return [get(i) for i in _ids("status = 'pending' ORDER BY created_at, rowid")]


def for_conversation(conversation_id: str) -> list[dict]:
    """Every request filed in one conversation, oldest first (any status)."""
    conn = storage.connect()
    try:
        ids = [r[0] for r in conn.execute(
            "SELECT id FROM approvals WHERE conversation_id = ? ORDER BY created_at, rowid", (conversation_id,))]
    finally:
        conn.close()
    return [get(i) for i in ids]


def customer_view(a: dict) -> dict:
    """What the customer may know about a request: the outcome, and once approved the reviewer's details
    (POL-CREDIT: notify and attach the memo); a pending request's details stay internal."""
    view = {"approval_id": a["id"], "kind": a["action"], "status": a["status"]}
    if a["status"] in ("approved", "edited"):
        view |= {"status": "approved", "details": (a["edited_payload"] or a["payload"]).get("details")}
    if a["status"] != "pending" and a["note"]:
        view["reviewer_note"] = a["note"]
    return view


def decided(limit: int = 20) -> list[dict]:
    """Most recent decisions first."""
    return [get(i) for i in _ids("status != 'pending' ORDER BY decided_at DESC, rowid DESC", limit)]


def pending_for(conversation_id: str, action: str) -> str | None:
    """A pending request of this kind already filed in this conversation, if any."""
    conn = storage.connect()
    try:
        row = conn.execute(
            "SELECT id FROM approvals WHERE status = 'pending' AND conversation_id = ? AND action = ? ORDER BY created_at, rowid",
            (conversation_id, action),
        ).fetchone()
    finally:
        conn.close()
    return row[0] if row else None


def file(conversation_id: str, turn: int, action: str, payload: dict) -> str:
    """Store a pending request and start its graph, which stops at interrupt()."""
    approval_id = f"APR-{uuid.uuid4().hex[:8]}"
    conn = storage.connect()
    try:
        with conn:
            conn.execute(
                "INSERT INTO approvals (id, conversation_id, turn, action, payload, status, created_at)"
                " VALUES (?, ?, ?, ?, ?, 'pending', ?)",
                (approval_id, conversation_id, turn, action, json.dumps(payload), storage.data_now()),
            )
    finally:
        conn.close()
    _graph(str(config.DB_PATH)).invoke({"approval_id": approval_id}, _thread(approval_id))
    return approval_id


def decide(approval_id: str, status: Decision, reviewer: str, note: str | None = None,
           payload: dict | None = None) -> dict:
    """Reviewer decision: resumes the request's graph (works after a restart). An edit keeps the original
    payload and stores the reviewer's version in edited_payload."""
    row = get(approval_id)
    if row is None or row["status"] != "pending":
        raise ValueError(f"{approval_id} is not pending")
    resume = {"status": status, "reviewer": reviewer, "note": note, "payload": payload if status == "edited" else None}
    _graph(str(config.DB_PATH)).invoke(Command(resume=resume), _thread(approval_id))
    return get(approval_id)


def execute(approval_id: str) -> None:
    """Carry out the action (simulated). Refuses without an approved or edited row (ADR-010)."""
    row = get(approval_id)
    if row is None or row["status"] not in ("approved", "edited"):
        raise PermissionError(f"{approval_id} is not approved")
    conn = storage.connect()
    try:
        with conn:
            conn.execute("UPDATE approvals SET executed_at = ? WHERE id = ?", (storage.data_now(), approval_id))
    finally:
        conn.close()
