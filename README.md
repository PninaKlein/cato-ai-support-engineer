# Cato AI Support Engineer

A conversational AI support engineer for Cato Networks, grounded in the public Cato knowledge base,
internal policies and synthetic telemetry.

**Status: work in progress.**

## Setup
Requires Python 3.12.
```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in the API keys; KB_CRAWLER_CONTACT is only needed to re-crawl
```

## Run the crawler
The pinned snapshot is already in `kb_snapshot/`, so this is only needed to re-crawl.
```bash
python -m src.ingestion.crawl --limit 10   # quick test run
python -m src.ingestion.crawl              # full crawl (~30 min, 1 request/s)
```
Options: `--limit N`, `--out DIR` (default `kb_snapshot`). Design: `docs/adr/002-kb-ingestion.md`.

## Run the tests
```bash
pytest -m "not llm"   # offline, no API keys needed
```

## Repo layout
| Folder | Content |
|---|---|
| `data/` | Task data bundle: policies, telemetry, tickets, eval sets (see `data/README.md`) |
| `docs/` | Architecture decision records (`docs/adr/`) and project docs |
| `kb_snapshot/` | Pinned KB crawl: raw articles, manifest, known gaps (see its README) |
| `src/` | Application code (`src/ingestion/`: KB crawler) |
| `tests/` | Offline pytest suite |
