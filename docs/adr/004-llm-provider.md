# ADR-004: LLM provider and models

- **Status:** Accepted
- **Date:** 2026-12-02

## Context
Budget is zero: the project must run on free tiers. A full eval run is about 170 LLM calls.

## Options considered
1. **Gemini Flash-Lite free tier, Groq `gpt-oss-120b` as fallback**: about 500 requests/day, good structured output / prompts may be used for training.
2. **Groq only**: very fast / about 200k tokens/day, cut to 100 requests/day from 2026-12-14.
3. **Gemini Flash**: stronger / only about 20 requests/day free.
4. **Local Ollama**: unlimited, offline / slower, weaker structured output.

## Decision
Gemini Flash-Lite as primary, Groq `gpt-oss-120b` as automatic fallback on rate-limit errors, behind one `llm.call()` function chosen by config. Embeddings and reranker run locally (ADR-006).
Fallback covers availability errors, not just rate limits: 429, 5xx (e.g. 503 "high demand") and timeouts (amended 2026-12-04).
Gemini 5xx is first retried twice (2 s, 4 s backoff), and the resolution prompt is capped at 20k characters (last KB excerpts dropped first) so Groq's free-tier request limit accepts it; retries are recorded in the LLM trace row (amended 2026-12-04, after the baseline scenario eval).

## Why
- The only free option with enough daily quota for development, a full eval run and the demo; good at structured (pydantic) output, and fallback keeps the demo alive on a 429.
- Training-use caveat is acceptable: all data is public or synthetic.

## Consequences
Free limits change and are low, so evals run in batches. Production would use a paid model with cost-aware routing.
