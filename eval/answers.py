"""answers.md (deliverable C): the 35 questions through run_turn(), the same code path as the chat.

Every question is a fresh one-turn conversation asked as a healthy demo account (no telemetry anomalies, two
sites so no site is assumed), so answers come from the KB. Citations, retrieved chunks, latency and tokens are
read from the traces. Run: python -m eval.answers [--only Q01,Q05] [--sleep 3]
"""

import argparse
import json
import statistics
import time
import uuid
from datetime import datetime, timezone

from src import config, storage
from src.graph import run_turn
from src.tools._common import sites

QUESTIONS = config.DATA_DIR / "eval" / "questions.jsonl"
OUT = config.ROOT / "answers.md"
DB = config.ROOT / "var" / "answers.sqlite"
REQUESTER = "maya.chen@meridian-air.com"  # ACC-1011: no telemetry anomalies, two sites, not the registered admin
KB_URL = "https://knowledge.catonetworks.com/"


def _rows(conversation_id: str, kind: str, step: str | None = None) -> list[dict]:
    conn = storage.connect()
    try:
        rows = conn.execute(
            "SELECT step, output, error, latency_ms, tokens FROM traces WHERE conversation_id = ? AND kind = ?"
            + (" AND step = ?" if step else "") + " ORDER BY id",
            (conversation_id, kind) + ((step,) if step else ()),
        ).fetchall()
    finally:
        conn.close()
    return [{"step": s, "output": json.loads(o) if o else {}, "error": e, "ms": ms, "tokens": t}
            for s, o, e, ms, t in rows]


def ask(question: dict) -> dict:
    conversation_id = f"answers-{question['question_id']}-{uuid.uuid4().hex[:6]}"  # always a new conversation
    start = time.monotonic()
    r = run_turn(conversation_id, REQUESTER, question["question"])
    latency = time.monotonic() - start
    searches = [row["output"] for row in _rows(conversation_id, "retrieval")]
    resolution = _rows(conversation_id, "agent", "resolution")
    excerpts = resolution[-1]["output"].get("knowledge", {}).get("excerpts", []) if resolution else []
    sections: dict[str, list[str]] = {}
    for c in excerpts:
        sections.setdefault(c["slug"], [])
        if c["section"] not in sections[c["slug"]]:
            sections[c["slug"]].append(c["section"])
    llm = _rows(conversation_id, "llm")
    return {
        "question": question, "reply": r.reply, "action": r.action, "flags": r.flags, "errors": r.errors,
        "citations": [{"id": c, "url": r.sources.get(c) or (KB_URL + c if not c.startswith(("POL-", "telemetry:")) else ""),
                       "sections": sections.get(c, [])} for c in r.citations],
        "question_hits": searches[0]["hits"] if searches else [],
        "finding_hits": [h for s in searches[1:] for h in s["hits"]],
        "latency_s": round(latency, 1),
        "tokens": sum(row["tokens"] or 0 for row in llm),
        "llm": [{"step": row["step"], "model": row["output"].get("model"), "fallback": row["output"].get("fallback_reason"),
                 "error": row["error"]} for row in llm],
        "mentions_site_or_ticket": _mentions(r.reply),
    }


def _mentions(reply: str) -> list[str]:
    """Site ids or names of the asking account, or ticket ids, found in a reply."""
    own = [s for s in sites().values() if s["customer_id"] == "ACC-1011"]
    words = [s["site_id"] for s in own] + [s["name"] for s in own] + ["TCK-", "T-0"]
    return [w for w in words if w in reply]


def _snapshot() -> str:
    m = json.loads((config.KB_SNAPSHOT_DIR / "manifest.json").read_text())
    return f"crawled {m['crawl_finished']}, {m['article_count']} articles, llms.txt sha256 {m['llms_txt_sha256'][:12]}…"


def render(results: list[dict]) -> str:
    snapshot = _snapshot()
    actions = {}
    for r in results:
        actions[r["action"]] = actions.get(r["action"], 0) + 1
    mentions = [f"{r['question']['question_id']} ({', '.join(r['mentions_site_or_ticket'])})"
                for r in results if r["mentions_site_or_ticket"]]
    lines = [
        "# answers.md: the 35 KB questions answered by the agent", "",
        f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC by `python -m eval.answers`, through `run_turn()`, "
        "the same code path as the chat. Each question is a new one-turn conversation.", "",
        f"**Asked as `{REQUESTER}` (ACC-1011, Meridian Airlines), a healthy account, so answers are KB-only:** its sites "
        "have no telemetry anomalies, and it has two sites, so no site is assumed for a product question.", "",
        f"- KB snapshot: {snapshot}",
        f"- Models: {config.GEMINI_MODEL}, fallback {config.GROQ_MODEL}",
        f"- {len(results)} questions; actions: " + ", ".join(f"{k} {v}" for k, v in sorted(actions.items())),
        f"- Latency per question: median {statistics.median(r['latency_s'] for r in results):.1f} s; tokens: "
        f"median {statistics.median(r['tokens'] for r in results):.0f}, total {sum(r['tokens'] for r in results)} "
        "(free tier, $0)",
        f"- Answers that mention a site or ticket: {', '.join(mentions) or 'none'}", "",
    ]
    for r in results:
        q = r["question"]
        lines += [f"## {q['question_id']} ({q['difficulty']}): {q['question']}", "", r["reply"], "",
                  f"**Action:** {r['action']}" + (f" · **flags:** {'; '.join(r['flags'])}" if r["flags"] else "")
                  + (f" · **issues:** {'; '.join(r['errors'])}" if r["errors"] else ""), "", "**Citations:**"]
        for c in r["citations"]:
            where = f" ({c['url']})" if c["url"] else ""
            secs = f": {'; '.join(c['sections'])}" if c["sections"] else ""
            lines.append(f"- `{c['id']}`{where}{secs}")
        if not r["citations"]:
            lines.append("- none")
        lines += ["", "**Top retrieved chunks** (question search; rerank score, fused RRF score):", "",
                  "| Chunk | Section | Rerank | Fused |", "|---|---|---|---|"]
        lines += [f"| `{h['chunk_id']}` | {h['section']} | {h['rerank_score']:.2f} | {h['fused_score']:.4f} |"
                  for h in r["question_hits"]]
        if r["finding_hits"]:
            lines.append("\nFinding searches: " + ", ".join(f"`{h['chunk_id']}` ({h['rerank_score']:.2f})"
                                                           for h in r["finding_hits"]))
        calls = ", ".join(f"{c['step']}: {c['model']}" + (f" (fallback: {c['fallback']})" if c["fallback"] else "")
                          + (" (failed)" if c["error"] else "") for c in r["llm"])
        lines += ["", f"**Latency:** {r['latency_s']} s · **tokens:** {r['tokens']} · **models:** {calls} · "
                  f"**KB snapshot:** {snapshot}", ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Answer the 35 questions through run_turn() and write answers.md.")
    parser.add_argument("--only", default=None, help="comma-separated question ids, e.g. Q01,Q05")
    parser.add_argument("--sleep", type=float, default=3.0, help="seconds between questions (free-tier pacing)")
    args = parser.parse_args()
    config.DB_PATH = DB
    only = set(args.only.split(",")) if args.only else None
    questions = [q for q in map(json.loads, QUESTIONS.read_text().splitlines()) if not only or q["question_id"] in only]
    results = []
    for i, q in enumerate(questions):
        if i and args.sleep:
            time.sleep(args.sleep)
        results.append(ask(q))
        print(f"{q['question_id']}: {results[-1]['action']}, {results[-1]['latency_s']} s", flush=True)
    out = OUT if not only else config.ROOT / "var" / "answers_partial.md"
    out.write_text(render(results))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
