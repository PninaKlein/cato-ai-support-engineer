"""Escalation tickets (ADR-007 tickets_created): written by guardrail_out, never by the LLM. Paging is simulated."""

import json
import sqlite3

from src import sla, storage

# How each queue is named to the customer (calm wording; the page and queue codes stay internal).
CUSTOMER_TEAM = {
    "security": "our security team",
    "sev1_oncall": "our on-call engineers",
    "billing": "our billing team",
    "tier2_support": "our support team",
}
SECURITY_FLAGS = ("injection:", "authority claim", "mentions another account")
RANK = {"tier2_support": 0, "billing": 0, "security": 1, "sev1_oncall": 2}  # tickets only move up


def customer_facing(flags: list[str]) -> bool:
    """A ticket opened because a guardrail flagged the message (injection, an authority claim, another account)
    stays internal: telling the sender would alarm a real customer and confirm detection to an attacker."""
    return not any(f.startswith(SECURITY_FLAGS) for f in flags)


def ticket_line(ticket: str, status: str, queue: str, priority: str) -> str:
    """The fixed sentence appended to the reply; the update cadence comes from sla_policy.md."""
    team, cadence = CUSTOMER_TEAM[queue], sla.update_cadence()[priority]
    if status == "created":
        return f"I've passed this to {team} (reference {ticket}); we'll update you {cadence}."
    if status == "rerouted":
        return f"I've moved your request (reference {ticket}) to {team}; we'll update you {cadence}."
    return f"Your request (reference {ticket}) is still with {team}."


def is_security(flags: list[str], area: str | None, evidence: list[dict]) -> bool:
    """A security flag, security events in the telemetry, or the security area."""
    security_events = any(
        e["tool"] == "get_events" and e["ok"] and e["data"] and e["data"].get("event_type") == "Security"
        and e["data"].get("total") for e in evidence
    )
    return any(f.startswith(SECURITY_FLAGS) for f in flags) or security_events or area == "security"


def queue_for(action: str, flags: list[str], area: str | None, evidence: list[dict],
              verdict_override: bool = False) -> str:
    """First match wins: security, then Sev-1, then billing, else tier 2."""
    if is_security(flags, area, evidence) or verdict_override:
        return "security"
    if action == "escalate_sev1":
        return "sev1_oncall"
    if area == "billing":
        return "billing"
    return "tier2_support"


def ticket_id(n: int) -> str:
    return f"T-{n:04d}"


def _page(conversation_id: str, turn: int, tid: str) -> None:
    storage.trace(conversation_id, turn, "page_sev1_oncall", "tool", input={"ticket_id": tid},
                  output={"paged": "sev1 on-call (simulated)"})


def open_or_get(conversation_id: str, turn: int, queue: str, *, account_id: str | None, site_id: str | None,
                severity: str, summary: str, evidence: dict) -> tuple[str, str, str]:
    """One ticket per conversation: (ticket id, "created" | "rerouted" | "open", queue it is in now).
    An open ticket is reused; it moves to security / sev1_oncall when a later turn needs a higher queue."""
    conn = storage.connect()
    try:
        row = conn.execute(
            "SELECT id, queue FROM tickets_created WHERE conversation_id = ? AND status = 'open' ORDER BY id",
            (conversation_id,),
        ).fetchone()
        if row and RANK[queue] <= RANK[row[1]]:
            return ticket_id(row[0]), "open", row[1]
        with conn:
            if row:
                conn.execute("UPDATE tickets_created SET queue = ?, severity = ? WHERE id = ?", (queue, severity, row[0]))
                n = row[0]
            else:
                n = conn.execute(
                    "INSERT INTO tickets_created (account_id, site_id, conversation_id, queue, severity, summary,"
                    " evidence, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (account_id, site_id, conversation_id, queue, severity, summary, json.dumps(evidence), storage.data_now()),
                ).lastrowid
    finally:
        conn.close()
    tid = ticket_id(n)
    if row:
        storage.trace(conversation_id, turn, "reroute_ticket", "tool",
                      input={"ticket_id": tid, "from": row[1], "to": queue}, output={"severity": severity})
    else:
        storage.trace(conversation_id, turn, "create_ticket", "tool",
                      input={"queue": queue, "severity": severity, "account_id": account_id, "site_id": site_id},
                      output={"ticket_id": tid})
    if queue == "sev1_oncall":
        _page(conversation_id, turn, tid)
    return tid, "rerouted" if row else "created", queue


def open_tickets() -> list[dict]:
    conn = storage.connect()
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute("SELECT * FROM tickets_created WHERE status = 'open' ORDER BY id DESC").fetchall()
    finally:
        conn.close()
    return [dict(r) | {"id": ticket_id(r["id"]), "evidence": json.loads(r["evidence"])} for r in rows]
