"""Retrieval metrics on the 35 questions (ADR-006, ADR-011): recall@5 and MRR at article level, plus
dense-only recall@20. Writes eval/retrieval_report.md.

Run: python -m eval.retrieval_metrics
"""

import json
import statistics
from datetime import datetime, timezone

from src import config, retrieval
from src.retrieval import COLLECTION
from src.tools import trace_context

QUESTIONS = config.DATA_DIR / "eval" / "questions.jsonl"
GOLD = config.ROOT / "eval" / "gold_labels.jsonl"
REPORT = config.ROOT / "eval" / "retrieval_report.md"


def _articles(slugs) -> list[str]:
    """Distinct articles in rank order."""
    return list(dict.fromkeys(slugs))


def _rank(articles: list[str], gold: set[str]) -> int | None:
    return next((i for i, s in enumerate(articles, 1) if s in gold), None)


def evaluate() -> list[dict]:
    gold = {g["question_id"]: g for g in map(json.loads, GOLD.read_text().splitlines())}
    trace_context.set(("eval:retrieval", 0))
    rows = []
    for q in map(json.loads, QUESTIONS.read_text().splitlines()):
        g = set(gold[q["question_id"]]["gold"])
        r = retrieval.search(q["question"], k=5)
        top5 = _articles(h.slug for h in r.hits)
        dense = retrieval._client().query_points(
            COLLECTION, query=retrieval.embed_query(q["question"]), using="dense", limit=20, with_payload=["slug"],
        ).points
        rows.append({
            "id": q["question_id"], "gold": sorted(g), "top5": top5, "rank": _rank(top5, g),
            "dense20": _rank(_articles(p.payload["slug"] for p in dense), g) is not None,
            "top_score": r.hits[0].rerank_score if r.hits else None,
            "verified": gold[q["question_id"]]["verified"],
        })
    return rows


def report(rows: list[dict]) -> str:
    n = len(rows)
    recall5 = sum(r["rank"] is not None for r in rows) / n
    mrr = sum(1 / r["rank"] for r in rows if r["rank"]) / n
    dense20 = sum(r["dense20"] for r in rows) / n
    hit_scores = [r["top_score"] for r in rows if r["rank"]]
    below = [r["id"] for r in rows if r["top_score"] < config.RETRIEVAL_THRESHOLD]
    lines = [
        "# Retrieval report",
        "",
        f"Generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC by `python -m eval.retrieval_metrics`. "
        f"Pipeline: dense ({config.EMBED_MODEL}) top {config.PREFETCH_K} + BM25 top {config.PREFETCH_K}, "
        f"RRF k={config.RRF_K}, rerank ({config.RERANK_MODEL}), keep 5 chunks.",
        "Article level: a question counts as a hit if any of its gold articles is among the articles of the "
        "top 5 chunks. Gold labels are ours (eval/gold_labels.jsonl); "
        f"{sum(r['verified'] for r in rows)}/{n} hand-verified so far.",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| recall@5 (hybrid + rerank) | {recall5:.3f} |",
        f"| MRR (hybrid + rerank) | {mrr:.3f} |",
        f"| recall@20 (dense only) | {dense20:.3f} |",
        "",
        "## Threshold",
        f"Top rerank score on hits: min {min(hit_scores):.2f}, median {statistics.median(hit_scores):.2f}. "
        f"Current `RETRIEVAL_THRESHOLD` = {config.RETRIEVAL_THRESHOLD}; questions below it: "
        f"{', '.join(below) or 'none'}.",
        "Tuned on these same 35 questions, which are all answerable from the KB, so it only shows that "
        "in-domain questions pass; there is no out-of-domain set to measure refusals.",
        "",
        "## Per question",
        "| Q | rank | dense@20 | top score | gold | top-5 articles |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['id']} | {r['rank'] or '-'} | {'yes' if r['dense20'] else 'no'} | {r['top_score']:.2f} | "
            f"{', '.join(r['gold'])} | {', '.join(r['top5'])} |"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    text = report(evaluate())
    REPORT.write_text(text)
    print(text.split("## Per question")[0])


if __name__ == "__main__":
    main()
