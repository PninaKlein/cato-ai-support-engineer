if # Runbook

How to run, operate and troubleshoot the Cato AI Support Engineer. Design is in [ARCHITECTURE.md](ARCHITECTURE.md);
the quick start is in the [README](../README.md).

## Setup and keys

- Python 3.12 (or Docker). `pip install -r requirements.txt` in a virtual environment.
- `cp .env.example .env` and set `GOOGLE_API_KEY` (Gemini, primary) and `GROQ_API_KEY` (fallback). Keys are read
  only from `.env`; it is git-ignored and excluded from the Docker image.
- Both providers are used on their free tiers: Gemini has a daily request quota and per-minute limits, Groq allows
  about 8,000 tokens per minute. See "LLM cost of each command" before running evals.
- "Now" is frozen at the data's time, 2026-08-28T17:00Z (`config.NOW`), for telemetry, SLAs and the ops report.

## Start, stop, health

| | Local | Docker |
|---|---|---|
| Start | `python -m streamlit run src/app.py` | `docker compose up --build` (add `-d` to detach) |
| Stop | Ctrl-C | `docker compose down` (add `-v` to also delete the data volume) |
| Health | http://localhost:8501/_stcore/health returns `ok` | the same; the container also reports `healthy` in `docker compose ps` |
| Qdrant server | set `QDRANT_URL` | `docker compose -f docker-compose.yml -f docker-compose.qdrant.yml up --build` |

The first request after a start is slower (about 10-20 s): it loads the index into Qdrant and the models into memory.

## Where data lives, and resetting it

| Path | Content | Reset |
|---|---|---|
| `var/cato.sqlite` | conversations (checkpoints), approvals, escalation tickets, traces | delete the file (stop the app first) |
| `var/qdrant/` | embedded Qdrant store, rebuilt from `index/` when missing | delete the folder |
| `var/models/` | retrieval models (downloaded on first use; in Docker they are in `/opt/models`) | delete to re-download |
| `var/eval.sqlite`, `var/answers.sqlite`, `var/recordings.sqlite`, `var/ops-demo.sqlite` | databases written by the scenario eval, the `answers.md` generator, the conversation recorder and the ops-report example | safe to delete |
| Docker volume `cato-var` | the same `var/` inside the container | `docker compose down -v` |

To start with no conversations, approvals or tickets, delete `var/cato.sqlite` while the app is stopped.

## Routine tasks

- **Reviewer decisions:** the Approvals tab lists pending requests with kind, account, details and an **unverified**
  label for MFA requests from someone who is not the registered admin. Edit the details if needed, then Approve or
  Reject. Unverified MFA resets should only be approved after confirming with the registered admin through a
  separate channel (POL-IDV). Execution is simulated; the decision is stored and traced. **The details of an approved
  request are sent to the customer as the approval memo**: the chat shows a notice, and the agent reports the outcome
  on the next turn; a rejection's note is shared as the reason.
- **Tickets:** the Tickets tab lists open escalation tickets with queue, severity and evidence. Tickets are created
  and moved between queues by code; there is no close action in the UI.
- **Daily ops report:** `python -m src.ops_report` writes `reports/ops-<date>.md` as of `config.NOW`; the Ops report
  tab shows the same content. `--db <file>` picks another database, `--as-of <ISO time>` another reference time.
- **Replay a conversation:** `python -m src.conversations replay conversations/SC-01/trace.jsonl`, or
  `python -m src.conversations replay --db var/cato.sqlite --conversation <id>` for a live conversation. The UI's
  sidebar shows the current conversation id.
- **Re-index** (after changing chunking or the embedding model): `python -m src.ingestion.build_index` (about
  15 minutes on CPU). Qdrant reloads the collection on the next start, because the index manifest changed.
- **Re-crawl the KB** (not needed to run): `python -m src.ingestion.crawl` (about 30 minutes at 1 request/s; needs
  `KB_CRAWLER_CONTACT` in `.env`), then re-index.

## LLM cost of each command

Run live evals only when they prove something you need; use `pytest -m "not llm"` (no LLM calls) after every change.

| Command | LLM calls (approx.) | Time |
|---|---|---|
| One chat turn | 2 | 5-25 s |
| `python -m src.conversations record SC-01 SC-03 SC-05` | 16 | 2 min |
| `python -m eval.answers` (35 questions) | 70 | 4-5 min |
| `python -m eval.scenario_eval --only SC-06` (2 turns x 3 runs) | about 12 + 3 judge | 2 min |
| `python -m eval.scenario_eval --runs 3` (full) | about 175 + 36 judge | 20 min |
| `python -m eval.retrieval_metrics`, `eval.scenario_eval --report-only`, `src.ops_report`, `pytest -m "not llm"` | 0 | seconds |


## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Replies "Sorry, I can't complete this right now", trace shows `RateLimitError` on both providers | Gemini quota used up and Groq's per-minute limit hit | wait (Gemini's daily quota resets at midnight US Pacific); avoid running evals and the app together |
| Trace shows `fallback: rate limit (429)` or `server error (503)` but replies are fine | Gemini busy or rate-limited; Groq answered | nothing to do; persistent 503s are retried twice before falling back |
| `Storage folder var/qdrant is already accessed by another instance of Qdrant client` | the embedded store allows one process; the app and an eval (or two apps) are running | stop the other process, or use the Qdrant server compose file |
| `Port 8501 is already in use` | another Streamlit (or the Docker app) is running | stop it, or `--server.port 8502` |
| `RuntimeError: index/ was built with … but EMBED_MODEL is …: rebuild the index` | `EMBED_MODEL` differs from the model the committed index was built with | unset the override, or rebuild the index |
| Groq `413 Request too large` | the resolution prompt exceeds Groq's free-tier limit | `RESOLUTION_MAX_CHARS` (20,000) keeps prompts below it; lower it if the limit changes |

## For developers

- Run `pytest -m "not llm"` after every change; it needs no API key and makes no LLM calls. GitHub Actions
  (`.github/workflows/tests.yml`) runs it on every pull request and push to `main`, builds the Docker image, runs
  the suite inside it, and checks that retrieval recall@5 stays at or above 0.95.
- A new pydantic model stored in the conversation state must be added to `STATE_TYPES` in `src/graph.py`;
  otherwise it is dropped when a conversation is reloaded (the log shows `Blocked deserialization of …`).
  `test_every_model_in_the_state_is_registered_with_the_checkpointer` fails when one is missing.
- A design change needs an ADR in `docs/adr/` (template: `000-template.md`).
