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

## How to run the demo
Needs the API keys in `.env`. The first start loads the committed index into embedded Qdrant (a few seconds).
```bash
python -m streamlit run src/app.py   # opens http://localhost:8501
```
1. In the sidebar, pick a customer email under "Log in as". Account, tier and sites come from the data.
2. **Chat**: try SC-01 as `tal.kowalski@atlas-eng.com`: "Since we swapped our core switch to a Nexus 9k the BGP
   session to the Socket at our Austin office flaps every few minutes with hold timer expired. Our timers are 10/30."
   Each reply shows its citations, action, guardrail flags, and expandable Diagnostics and Steps.
3. **Approvals**: as `nina.haddad@meridian-air.com`, ask for the SLA credit for INC-4471 (SC-03). The request appears
   in the Approvals tab; edit the details if needed, then Approve or Reject.

"New conversation" starts a new thread; changing the login does too.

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
| `src/` | Application code: `app.py` (demo UI), `graph.py` (entry point), `agents/`, `tools/`, `ingestion/` |
| `tests/` | Offline pytest suite |
