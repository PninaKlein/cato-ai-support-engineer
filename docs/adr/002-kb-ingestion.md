# ADR-002: KB ingestion (crawler and pinned snapshot)

- **Status:** Accepted
- **Date:** 2026-12-01

## Context
The brief requires our own polite crawl of the public Cato KB and a pinned, reproducible
snapshot (date + content hashes) committed with the repo.

## Options considered
1. **llms.txt index + raw `/docs/<slug>.md` files**: the site publishes both; clean Markdown with
   YAML front matter, so no HTML parsing. Depends on the site keeping llms.txt current.
2. **HTML crawl + HTML-to-Markdown conversion**: works on any site, but noisier text, more code.

## Decision
Option 1: a sequential crawler (`src/ingestion/crawl.py`) that stores articles byte-for-byte and
writes `manifest.json` (sha256 per article) and `failures.jsonl`.
- **D1** Slug = URL filename stem, so resume knows the file name before downloading.
- **D2** Only `https://knowledge.catonetworks.com/docs/<slug>.md` (English, same host).
- **D3** Atomic writes (`.tmp` + `os.replace`): a crash never leaves a truncated "complete" file.
- **D4** Title falls back to the llms.txt link text; dates stored as ISO strings.
- **D5** Front matter via `yaml.safe_load`; an empty leading block is skipped; none -> `{}`.
- **D6** `failures.jsonl` is append-only history; `failure_count` counts the current run.
- **D7** Exit 0 = done (even with failures), 1 = robots.txt/llms.txt unreachable or no contact,
  2 = robots.txt disallows `/docs/`. A robots.txt 404 means allow all.
- **D8** Progress (done/total, failures, elapsed, ETA) every 50 articles.
- **Politeness:** robots.txt checked per URL; Crawl-delay or 1 s before every request; 3 attempts
  on 429/5xx/timeouts with backoff and Retry-After (capped at 60 s); User-Agent with a contact
  address from `KB_CRAWLER_CONTACT` in `.env`.
- **Redirects are not followed** (recorded as failures), so every fetched URL was robots-checked.

## Why
- Clean Markdown keeps the section structure that chunking and citations need.
- Hashes + raw files make the snapshot reproducible and let chunking change without a re-crawl.
- Simple to defend: one sequential loop, honest failure log, no hidden retries or redirects.

## Consequences
- Snapshot 2026-12-01: 1536/1537 articles. The one gap (an EA page whose 301 leads to a 404) is
  documented in `kb_snapshot/README.md`. Following safe redirects was tried and dropped: no gain.
- Re-crawling rewrites the manifest; incremental re-crawl with change detection would need
  manifest carry-forward (revisit only if we do that bonus).
