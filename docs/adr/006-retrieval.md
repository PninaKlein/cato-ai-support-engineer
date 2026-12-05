# ADR-006: Retrieval

- **Status:** Accepted
- **Date:** 2026-12-02

## Context
The brief requires embeddings plus lexical retrieval with a justified fusion, reranking, a confidence threshold that triggers refusal or routing, metadata for filtering and citations, and recall@k / MRR reported separately from answer quality. It should also show a path to production; the LLM budget is free tier only (ADR-004).

## Options considered
1. **Qdrant (embedded locally, server in compose)**: production vector DB with native hybrid search and RRF; same code in both modes / one more dependency.
2. **numpy + BM25 library**: simplest / hand-written fusion, no production story beyond "replace it".
3. **Postgres + pgvector**: one DB for everything / needs Docker and a BM25 extension.

## Decision
- Store: Qdrant, one collection with a dense vector (`BAAI/bge-small-en-v1.5`, cosine) and a sparse BM25 vector per chunk, plus payload (slug, section, url, updated, source). Embedded mode (`path`) by default; `QDRANT_URL` switches to a server.
- Search: top 20 dense + top 20 BM25, fused by Qdrant's reciprocal rank fusion (score = Σ 1/(k + rank)).
- Rerank: local cross-encoder `cross-encoder/ms-marco-MiniLM-L-6-v2` on the fused top 20, keep top 5.
- Threshold: if the best reranker score is below a cut-off tuned on the 35 questions, the agent says the KB does not cover it and offers a human.
- Chunks and embeddings are committed; the collection is loaded from them at startup in seconds.
- Models run via fastembed (ONNX, no torch); the cross-encoder is `Xenova/ms-marco-MiniLM-L-6-v2`, the ONNX export of the same model. RRF uses k = 60.

Two-stage retrieval in chat: search A uses the customer message + triage summary (reranked on the summary); search B runs once per telemetry finding (e.g. "BGP route limit reached"), on the finding text alone. Each finding's top article goes first, expanded up to 1,200 tokens; search A's hits fill the rest of a 4,000-token budget as single chunks, only the top one expanded. Why: customers describe symptoms, while the root cause often shows only in telemetry, so one blended query let the long message drown the finding. The small cross-encoder also scores long queries poorly, and a single chunk such as a playbook's "Symptoms" section lacks the fix that follows it.

When a turn has a security signal (injection, authority-claim or other-account flag, security events, or the security area), POL-SEC is always added to the excerpts, ahead of the searched ones; likewise POL-CRED when a pasted credential was redacted.

## Why
- RRF combines ranks, so BM25 and cosine scores never need calibrating against each other.
- All local: retrieval spends no LLM quota and works offline in the demo.
- Embedded today, server tomorrow, with no code change.

## Consequences
Embedded Qdrant allows one process at a time; evals and the app share it by running in turn (or via the server). Gold articles for the 35 questions are labelled by us (reviewers hold the keys).
