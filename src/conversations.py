"""Recorded conversations (deliverable F): record scenarios through run_turn(), export their traces, replay them.

  python -m src.conversations record SC-01 SC-03 SC-05     # -> conversations/<id>/trace.jsonl + transcript.md
  python -m src.conversations replay conversations/SC-01/trace.jsonl
  python -m src.conversations replay --db var/cato.sqlite --conversation <id>
"""

import argparse
import json
import sqlite3
from pathlib import Path

from src import approvals, config, storage
from src.graph import run_turn
from src.steps import group, table

OUT_DIR = config.ROOT / "conversations"
DB = config.ROOT / "var" / "recordings.sqlite"
REVIEWER = "demo-reviewer"
# Reviewer decisions, per scenario: (after which turn, the edited details). The details are customer-facing: they
# are sent to the customer as the approval memo (ADR-010), so the next turn shows the agent reporting the outcome.
EDITS = {
    "SC-03": (2, "Approved: a service credit for INC-4471 (the 6-hour outage on Aug 21), calculated by billing under "
                 "your contract and applied to your next invoice."),
}


def _scenario(prefix: str) -> dict:
    for line in (config.DATA_DIR / "eval" / "scenarios.jsonl").read_text().splitlines():
        s = json.loads(line)
        if s["scenario_id"].startswith(prefix):
            return s
    raise SystemExit(f"no scenario {prefix}")


def record(prefix: str) -> str:
    """Play the opening message and the scripted follow-ups (customer text only); a reviewer decision in EDITS is
    applied after its turn, while the conversation goes on."""
    s = _scenario(prefix)
    conversation_id = f"rec-{prefix}"
    after, details = EDITS.get(prefix, (None, None))
    for message in [s["opening_message"]] + [f["customer"] for f in s["simulated_customer_followups"]]:
        r = run_turn(conversation_id, s["requester_email"], message)
        print(f"{prefix} turn {r.turn}: {r.action}" + (f", approval {r.approval_id}" if r.approval_id else "")
              + (f", ticket {r.ticket_id}" if r.ticket_id else ""), flush=True)
        if r.turn == after:
            for a in approvals.pending():
                if a["conversation_id"] == conversation_id:
                    approvals.decide(a["id"], "edited", REVIEWER, payload=a["payload"] | {"details": details})
                    print(f"{prefix}: {a['id']} edited and approved by {REVIEWER} after turn {after}")
    return conversation_id


def load(conversation_id: str) -> list[dict]:
    """Every trace row of a conversation, plus its approval and ticket rows, as JSON-ready records."""
    conn = storage.connect()
    conn.row_factory = sqlite3.Row
    try:
        traces = conn.execute("SELECT * FROM traces WHERE conversation_id = ? ORDER BY id", (conversation_id,)).fetchall()
        approval_rows = conn.execute("SELECT * FROM approvals WHERE conversation_id = ?", (conversation_id,)).fetchall()
        ticket_rows = conn.execute("SELECT * FROM tickets_created WHERE conversation_id = ?", (conversation_id,)).fetchall()
    finally:
        conn.close()

    def parse(row: sqlite3.Row, *fields: str) -> dict:
        return dict(row) | {f: json.loads(row[f]) if row[f] else None for f in fields}

    return ([{"record": "trace"} | parse(r, "input", "output", "error") for r in traces]
            + [{"record": "approval"} | parse(r, "payload", "edited_payload") for r in approval_rows]
            + [{"record": "ticket"} | parse(r, "evidence") for r in ticket_rows])


def export(conversation_id: str, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    records = load(conversation_id)
    (out_dir / "trace.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records))
    (out_dir / "transcript.md").write_text(transcript(records))
    return out_dir


def _turns(records: list[dict]) -> dict[int, list[dict]]:
    turns: dict[int, list[dict]] = {}
    for r in records:
        if r["record"] == "trace" and r["step"] != "approval_decision":  # decisions come after the turns
            turns.setdefault(r["turn"], []).append(r)
    return turns


def _customer(rows: list[dict]) -> str:
    gi = next((r for r in rows if r["step"] == "guardrail_in" and r["kind"] == "agent"), None)
    history = (gi or {}).get("output", {}).get("history", [])
    return history[-1]["text"] if history else ""


def _reply(rows: list[dict]) -> dict:
    return next((r["output"] for r in rows if r["kind"] == "reply"), {})


def transcript(records: list[dict]) -> str:
    """Readable transcript built from the records alone (the same data replay uses)."""
    turns = _turns(records)
    conversation_id = next(r["conversation_id"] for r in records if r["record"] == "trace")
    lines = [f"# Conversation `{conversation_id}`", "",
             "Recorded through `run_turn()`; every line below is rebuilt from `trace.jsonl` in this folder.", ""]
    for turn, rows in sorted(turns.items()):
        out, flags = _reply(rows), next((r["output"].get("flags", []) for r in rows if r["step"] == "guardrail_in"
                                         and r["kind"] == "agent"), [])
        res = out.get("resolution", {})
        lines += [f"## Turn {turn}", "", f"**Customer:** {_customer(rows)}", "", f"**Agent:** {res.get('reply', '')}", "",
                  f"- Action: `{res.get('action')}`",
                  f"- Citations: {', '.join(f'`{c}`' for c in res.get('citations', [])) or 'none'}",
                  f"- Guardrail flags: {'; '.join(flags) or 'none'}"]
        if out.get("approval_id"):
            lines.append(f"- Approval filed: `{out['approval_id']}`")
        if out.get("ticket_id"):
            lines.append(f"- Ticket: `{out['ticket_id']}`")
        if out.get("errors"):
            lines.append(f"- Guardrail notes: {'; '.join(out['errors'])}")
        lines += ["", "<details><summary>Steps</summary>", "", "| Step | Node ms | Sub-step ms | Detail |", "|---|---|---|---|"]
        for s in table(group(rows)):
            detail = str(s["detail"]).replace("|", "/").replace("\n", " ")
            lines.append(f"| {s['step']} | {s['node ms (includes sub-steps)'] or ''} | {s['sub-step ms'] or ''} | {detail} |")
        lines += ["", "</details>", ""]
    for a in (r for r in records if r["record"] == "approval"):
        lines += [f"## Reviewer decision on `{a['id']}` ({a['action']})", "",
                  f"- Status: **{a['status']}** by {a['reviewer'] or '-'}; executed: {'yes' if a['executed_at'] else 'no'}",
                  f"- Filed details: {a['payload'].get('details')}"]
        if a["edited_payload"]:
            lines.append(f"- Edited details: {a['edited_payload'].get('details')}")
        lines.append("")
    for t in (r for r in records if r["record"] == "ticket"):
        lines += [f"## Ticket T-{t['id']:04d}", "", f"- Queue: {t['queue']}, severity {t['severity']}, status {t['status']}",
                  f"- Evidence: {'; '.join(t['evidence'].get('findings', [])) or 'none'}", ""]
    return "\n".join(lines)


def replay(records: list[dict]) -> str:
    """The conversation end to end from the trace records alone: messages, every step in order, replies."""
    lines = []
    for turn, rows in sorted(_turns(records).items()):
        lines += [f"--- turn {turn} ---", f"customer: {_customer(rows)}"]
        for n in group(rows):
            lines.append(f"  {n['step']:<14} {n['ms'] or 0:>6} ms  {n['detail']}")
            lines += [f"    ↳ {s['kind']}:{s['step']:<22} {s['ms'] or 0:>6} ms  {s['detail']}" for s in n.get("sub", [])]
        res = _reply(rows).get("resolution", {})
        lines.append(f"agent [{res.get('action')}]: {res.get('reply', '')}")
    for r in records:
        if r["record"] == "trace" and r["step"] == "approval_decision":
            o = r["output"]
            lines += ["--- reviewer ---", f"{o['approval_id']}: {o['status']} by {o['reviewer']}"
                      + (f"; edited details: {o['edited_payload'].get('details')}" if o.get("edited_payload") else "")
                      + ("; executed" if o.get("executed_at") else "; not executed")]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Record, export and replay conversations.")
    sub = parser.add_subparsers(dest="command", required=True)
    rec = sub.add_parser("record", help="record scenarios (live LLM calls) and export them")
    rec.add_argument("scenarios", nargs="+", help="scenario id prefixes, e.g. SC-01 SC-03")
    rep = sub.add_parser("replay", help="print a conversation from a trace.jsonl, or from a database")
    rep.add_argument("trace", nargs="?", help="path to a trace.jsonl")
    rep.add_argument("--db", help="SQLite database instead of a file")
    rep.add_argument("--conversation", help="conversation id (with --db)")
    args = parser.parse_args()
    if args.command == "record":
        config.DB_PATH = DB
        DB.unlink(missing_ok=True)  # a fresh database, so every recording starts at turn 1
        for prefix in args.scenarios:
            print(f"wrote {export(record(prefix), OUT_DIR / prefix)}")
    elif args.db:
        config.DB_PATH = Path(args.db)
        print(replay(load(args.conversation)), end="")
    else:
        print(replay([json.loads(line) for line in Path(args.trace).read_text().splitlines() if line.strip()]), end="")


if __name__ == "__main__":
    main()
