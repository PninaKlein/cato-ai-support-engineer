"""Retrieval metrics on the 35 questions (ADR-006, ADR-011): recall@5 and MRR at article level, plus
dense-only recall@20, and a failure analysis that follows each failing query through every stage (dense, BM25,
fusion, rerank). Writes eval/retrieval_report.md. No LLM calls: retrieval runs on local models.

Run: python -m eval.retrieval_metrics [--min-recall 0.95]   (CI fails below the given recall@5)
"""

import argparse
import json
import statistics
import sys
from datetime import datetime, timezone

from qdrant_client import models

from src import config, retrieval
from src.retrieval import COLLECTION
from src.tools import trace_context

QUESTIONS = config.DATA_DIR / "eval" / "questions.jsonl"
GOLD = config.ROOT / "eval" / "gold_labels.jsonl"
REPORT = config.ROOT / "eval" / "retrieval_report.md"
CASES = config.ROOT / "eval" / "retrieval_cases.json"  # conversation queries + our written diagnosis per failure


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


def stages(query: str, gold: set[str], rerank_query: str | None = None) -> dict:
    """Best rank of a gold article at each stage, with the same calls as retrieval.search (top 20 each)."""
    client, n = retrieval._client(), config.PREFETCH_K

    def first(slugs: list[str]) -> int | None:
        return next((i for i, s in enumerate(slugs, 1) if s in gold), None)

    def points(**kw):
        return client.query_points(COLLECTION, limit=n, with_payload=True, **kw).points

    dense = points(query=retrieval.embed_query(query), using="dense")
    bm25 = points(query=retrieval.sparse_query(query), using="bm25")
    fused = points(prefetch=[models.Prefetch(query=retrieval.embed_query(query), using="dense", limit=n),
                             models.Prefetch(query=retrieval.sparse_query(query), using="bm25", limit=n)],
                   query=models.RrfQuery(rrf=models.Rrf(k=config.RRF_K)))
    scores = retrieval.rerank(rerank_query or query, [p.payload["text"] for p in fused])
    reranked = [p for p, _ in sorted(zip(fused, scores), key=lambda x: x[1], reverse=True)]
    return {
        "dense": first([p.payload["slug"] for p in dense]), "bm25": first([p.payload["slug"] for p in bm25]),
        "fused": first([p.payload["slug"] for p in fused]), "rerank": first([p.payload["slug"] for p in reranked]),
        "top": [p.payload["chunk_id"] for p in reranked[:3]],
    }


def analysis(rows: list[dict]) -> str:
    """Failure analysis: every question whose gold article is not ranked first, plus the conversation cases."""
    cases = json.loads(CASES.read_text())
    questions = {q["question_id"]: q for q in map(json.loads, QUESTIONS.read_text().splitlines())}
    items = []
    for r in rows:
        if r["rank"] != 1:
            q = questions[r["id"]]
            items.append((r["id"], ", ".join(r["gold"]), stages(q["question"], set(r["gold"])),
                          cases["questions"].get(r["id"], {}), "top 5" if r["rank"] else "not in top 5"))
    for c in cases["conversations"]:
        items.append((f"{c['id']} turn {c['turn']}", c["missing"],
                      stages(c["query"], {c["missing"]}, c["rerank_query"]), c, c["observed"]))

    def cell(v):
        return str(v) if v else "-"

    lines = ["## Failure analysis", "",
             "Each failing query is followed through the pipeline: the best rank of the expected article in the dense "
             f"top {config.PREFETCH_K}, the BM25 top {config.PREFETCH_K}, after RRF fusion and after the cross-encoder "
             "rerank (the agent keeps the top 5). Ranks are recomputed by `eval/retrieval_metrics.py`; the "
             "classification, cause and fix are our analysis, kept in `eval/retrieval_cases.json`. Question-set "
             "failures are every question whose gold article is not ranked first. Conversation cases are the articles "
             "the scenario eval reported as missing; their queries are the ones the agent issued in the final scenario "
             f"eval run ({cases['source'].split('(')[1].split(')')[0]}).", "",
             "| Case | Expected article | Dense | BM25 | Fused | Rerank | Outcome | Class |",
             "|---|---|---|---|---|---|---|---|"]
    for name, gold, s, c, outcome in items:
        lines.append(f"| {name} | {gold} | {cell(s['dense'])} | {cell(s['bm25'])} | {cell(s['fused'])} | "
                     f"{cell(s['rerank'])} | {outcome} | {c.get('class', 'not analysed yet')} |")
    lines.append("")
    for name, gold, s, c, _ in items:
        lines += [f"**{name}** (`{gold}`). {c.get('cause', 'Not analysed yet.')}",
                  f"Top reranked chunks: {', '.join(f'`{x}`' for x in s['top'])}. *Fix:* {c.get('fix', '-')}", ""]
    lines += ["**Patterns.** (1) Customer wording and KB wording differ (\"slow\" vs \"link quality SLA\"; a limit stated "
              "inside a procedure), so the question search alone often misses playbooks. (2) Telemetry findings worded "
              "as raw numbers retrieve generic monitoring pages, and weak finding hits crowd the question's hits out of "
              "the prompt. (3) Articles expected only through a policy's cross-reference are never searched for. "
              "(4) Two cases are not retrieval failures: the content was found and the gold label or the generation "
              "is the gap.", ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Retrieval metrics and failure analysis.")
    parser.add_argument("--min-recall", type=float, default=None, help="exit 1 if recall@5 is below this (for CI)")
    args = parser.parse_args()
    rows = evaluate()
    text = report(rows).rstrip("\n") + "\n\n" + analysis(rows)
    REPORT.write_text(text)
    print(text.split("## Per question")[0])
    recall = sum(r["rank"] is not None for r in rows) / len(rows)
    if args.min_recall is not None and recall < args.min_recall:
        sys.exit(f"recall@5 {recall:.3f} is below the required {args.min_recall}")


if __name__ == "__main__":
    main()
