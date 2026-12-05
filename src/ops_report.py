"""Daily operations report (ADR-012): one deterministic function, rendered to reports/ops-<date>.md and the
Reviewer page. No LLM. Run: python -m src.ops_report [--as-of 2026-08-28T17:00:00Z] [--db path]
"""

import argparse
import json
import sqlite3
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

from pydantic import BaseModel

from src import approvals, config, sla, storage, tickets
from src.tools._common import accounts
from src.tools._common import tickets as data_tickets

FORCED = ("repeat contact", "injection flagged", "verdict override", "blocked:", "approval not filed")


class QueueRow(BaseModel):
    queue: str
    priority: str
    count: int


class SlaRow(BaseModel):
    ticket_id: str
    source: str  # "data" (tickets.jsonl) or "agent" (tickets_created)
    account: str
    tier: str
    priority: str
    queue: str
    created_at: datetime
    due_at: datetime
    elapsed_pct: int
    left_minutes: int  # target minus elapsed, in the target's own time (business hours, or 24x7 for P1)
    business: bool
    status: str  # breached | at risk | on track


class Escalation(BaseModel):
    ticket_id: str
    created_at: datetime
    queue: str
    severity: str
    account: str
    reason: str


class PendingApproval(BaseModel):
    approval_id: str
    kind: str
    account: str
    age_hours: float
    unverified: bool
    details: str


class OpsReport(BaseModel):
    as_of: datetime
    headline: str
    queue: list[QueueRow]
    sla: list[SlaRow]
    escalations: list[Escalation]
    approvals: list[PendingApproval]


def _ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _sla_row(ticket_id, source, account, priority, queue, created, as_of, area=None) -> SlaRow:
    tier = accounts().get(account, {}).get("tier", "Standard")  # identity and tier from accounts.csv
    target = sla.first_response_target(priority, tier, area)
    elapsed = sla.elapsed_minutes(created, as_of, target.business)
    pct = elapsed / target.minutes
    status = "breached" if pct >= 1 else "at risk" if pct >= config.SLA_AT_RISK else "on track"
    return SlaRow(ticket_id=ticket_id, source=source, account=account or "unidentified", tier=tier, priority=priority,
                  queue=queue, created_at=created, due_at=sla.due_at(created, target),
                  elapsed_pct=round(pct * 100), left_minutes=round(target.minutes - elapsed),
                  business=target.business, status=status)


def _open_tickets(as_of: datetime) -> list[SlaRow]:
    rows = []
    for t in data_tickets():
        created = _ts(t["created_at"])
        if t["status"] == "open" and created <= as_of:
            action = "escalate_sev1" if t["priority"] == "P1" else "escalate_human"
            queue = tickets.queue_for(action, [], t["product_area"], [])
            rows.append(_sla_row(t["ticket_id"], "data", t["customer_id"], t["priority"], queue, created, as_of,
                                 t["product_area"]))
    for t in tickets.open_tickets():
        created = _ts(t["created_at"])
        if created <= as_of:  # records stamped after as_of did not exist yet
            priority = "P1" if t["severity"] == "Sev-1" else t["severity"]
            rows.append(_sla_row(t["id"], "agent", t["account_id"], priority, t["queue"], created, as_of))
    order = {"breached": 0, "at risk": 1, "on track": 2}
    return sorted(rows, key=lambda r: (order[r.status], r.due_at, r.ticket_id))  # most overdue / soonest due first


def _reason(conn: sqlite3.Connection, ticket_id: str) -> str:
    row = conn.execute(
        "SELECT output FROM traces WHERE kind = 'reply' AND json_extract(output, '$.ticket_id') = ? ORDER BY id",
        (ticket_id,),
    ).fetchone()
    if not row:
        return "no trace found"
    out = json.loads(row[0])
    forced = [e for e in out.get("errors", []) if e.startswith(FORCED)]
    return "; ".join(forced) or f"agent chose {out['resolution']['action']}"


def _escalations(as_of: datetime) -> list[Escalation]:
    since = as_of - timedelta(hours=config.ESCALATION_WINDOW_H)
    conn = storage.connect()
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute("SELECT * FROM tickets_created ORDER BY id").fetchall()
        return [Escalation(ticket_id=tickets.ticket_id(r["id"]), created_at=_ts(r["created_at"]), queue=r["queue"],
                           severity=r["severity"], account=r["account_id"] or "unidentified",
                           reason=_reason(conn, tickets.ticket_id(r["id"])))
                for r in rows if since < _ts(r["created_at"]) <= as_of]
    finally:
        conn.close()


def _approvals(as_of: datetime) -> list[PendingApproval]:
    out = []
    for a in approvals.pending():
        created = _ts(a["created_at"])
        if created <= as_of:
            p = a["payload"]
            out.append(PendingApproval(
                approval_id=a["id"], kind=a["action"], account=p.get("customer_id") or "unidentified",
                age_hours=round((as_of - created).total_seconds() / 3600, 1),
                unverified=p.get("verified") is False, details=p.get("details", "")))
    return out


def build_ops_report(as_of: datetime) -> OpsReport:
    """as_of is the data's time (config.NOW by default), never the wall clock."""
    sla_rows = _open_tickets(as_of)
    status = Counter(r.status for r in sla_rows)
    queue = Counter((r.queue, r.priority) for r in sla_rows)
    escalations, pending = _escalations(as_of), _approvals(as_of)
    unverified = sum(a.unverified for a in pending)
    headline = (f"{len(sla_rows)} open tickets: {status['breached']} breached, {status['at risk']} at risk · "
                f"{len(escalations)} escalations in the last {config.ESCALATION_WINDOW_H}h · "
                f"{len(pending)} approvals pending ({unverified} unverified)")
    return OpsReport(
        as_of=as_of, headline=headline, sla=sla_rows, escalations=escalations, approvals=pending,
        queue=[QueueRow(queue=q, priority=p, count=n) for (q, p), n in sorted(queue.items())],
    )


def _t(d: datetime) -> str:
    return d.strftime("%Y-%m-%d %H:%M")


def _span(minutes: int) -> str:
    d, h, m = minutes // 1440, minutes % 1440 // 60, minutes % 60
    return f"{d}d {h}h" if d else f"{h}h {m}m" if h else f"{m}m"


def _left(s: SlaRow, as_of: datetime) -> str:
    """Breached: calendar time since the due time. Otherwise: target time left, in business hours if the
    target counts business hours (what the status measures)."""
    if s.status == "breached":
        return f"overdue {_span(int((as_of - s.due_at).total_seconds() // 60))}"
    return f"{_span(s.left_minutes)} {'business time ' if s.business else ''}left"


def render_markdown(r: OpsReport) -> str:
    lines = [f"# Daily operations report: {r.as_of:%Y-%m-%d}", "", f"**{r.headline}**", "",
             f"As of {_t(r.as_of)} UTC (the data's reference time).", "", "## Queue (open tickets)", ""]
    priorities = sorted({q.priority for q in r.queue})
    counts = {(q.queue, q.priority): q.count for q in r.queue}
    lines += ["| Queue | " + " | ".join(priorities) + " | Total |", "|---|" + "---|" * (len(priorities) + 1)]
    for queue in sorted({q.queue for q in r.queue}):
        cells = [counts.get((queue, p), 0) for p in priorities]
        lines.append(f"| {queue} | " + " | ".join(map(str, cells)) + f" | {sum(cells)} |")
    lines += ["", "## SLA status (first response)", "",
              "| Ticket | Source | Account | Tier | Priority | Queue | Created | Due | Status | Overdue / left |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for s in r.sla:
        status = s.status if s.status == "on track" else f"**{s.status}**"
        lines.append(f"| {s.ticket_id} | {s.source} | {s.account} | {s.tier} | {s.priority} | {s.queue} | "
                     f"{_t(s.created_at)} | {_t(s.due_at)} | {status} | {_left(s, r.as_of)} |")
    lines += ["", f"## Escalations (last {config.ESCALATION_WINDOW_H}h)", ""]
    if r.escalations:
        lines += ["| Ticket | Created | Queue | Severity | Account | Reason |", "|---|---|---|---|---|---|"]
        lines += [f"| {e.ticket_id} | {_t(e.created_at)} | {e.queue} | {e.severity} | {e.account} | {e.reason} |"
                  for e in r.escalations]
    else:
        lines.append("None.")
    lines += ["", "## Pending approvals", ""]
    if r.approvals:
        lines += ["| Approval | Type | Account | Age (h) | Verification | Details |", "|---|---|---|---|---|---|"]
        lines += [f"| {a.approval_id} | {a.kind} | {a.account} | {a.age_hours} | "
                  f"{'**unverified**' if a.unverified else '-'} | {a.details} |" for a in r.approvals]
    else:
        lines.append("None.")
    open_h, close_h = sla.policy().hours
    lines += ["", "---", "",
              f"Targets from data/sla_policy.md. Business hours Mon-Fri {open_h:02d}:00-{close_h:02d}:00 **UTC** "
              "(the data has no customer region); P1 runs 24x7. At risk = "
              f"{config.SLA_AT_RISK:.0%} or more of the first-response target elapsed. The data records no responses, "
              "so every open ticket is still on its first-response clock and no update is due yet. Agent tickets and "
              "approvals are stamped with the data's time (ADR-012), so their age at the reference time is 0. "
              f"Conversation state: {config.DB_PATH.name}."]
    return "\n".join(lines) + "\n"


def write(report: OpsReport) -> Path:
    config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = config.REPORTS_DIR / f"ops-{report.as_of:%Y-%m-%d}.md"
    path.write_text(render_markdown(report))
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Write the daily operations report.")
    parser.add_argument("--as-of", default=None, help="ISO time; default config.NOW (the data's reference time)")
    parser.add_argument("--db", default=None, help="SQLite file with tickets, approvals and traces")
    args = parser.parse_args()
    if args.db:
        config.DB_PATH = Path(args.db)
    path = write(build_ops_report(_ts(args.as_of) if args.as_of else config.NOW))
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
