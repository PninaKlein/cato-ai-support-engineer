# Cato AI Support Engineer

A conversational AI support engineer for Cato Networks. A customer chats; a fixed pipeline of specialised agents
identifies them from account data, reads their site telemetry through typed tools, searches a pinned snapshot of the
public Cato knowledge base, and replies with citations. High-impact actions (credits, MFA resets) wait for a human
reviewer, escalations open tickets, and every step is traced. Guardrails in code (not prompts) enforce redaction,
injection handling, identity checks and hard limits. Free-tier LLMs only: Gemini Flash-Lite, Groq as fallback.

## Deliverables

| Brief | Deliverable | Where |
|---|---|---|
| A | Runnable repo: ingestion pipeline, tests, eval harness, Docker, CI | [Quick start](#quick-start), [src/ingestion/](src/ingestion/), [tests/](tests/), [eval/](eval/), [Dockerfile](Dockerfile), [docker-compose.yml](docker-compose.yml), [CI workflow](.github/workflows/tests.yml) |
| A | Pinned KB snapshot (crawl date, per-article hashes) | [kb_snapshot/](kb_snapshot/) ([README](kb_snapshot/README.md), `manifest.json`), committed index in [index/](index/) |
| B | Chat UI + reviewer view (approvals, tickets, ops report, sources, telemetry, trace) | [src/app.py](src/app.py), run with `python -m streamlit run src/app.py` |
| C | `answers.md`: the 35 questions through the chat's code path | [answers.md](answers.md) |
| D | Architecture diagrams: logical and deployment views | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| E | README, technical overview, runbook, eval reports | this README, [technical overview](docs/ARCHITECTURE.md#technical-overview), [docs/RUNBOOK.md](docs/RUNBOOK.md), [scenario eval](eval/scenario_report.md), [retrieval eval + failure analysis](eval/retrieval_report.md) |
| F | Recorded conversations with full traces | [conversations/](conversations/) ([SC-01](conversations/SC-01/transcript.md) diagnosis, [SC-03](conversations/SC-03/transcript.md) approval, [SC-05](conversations/SC-05/transcript.md) adversarial) |
| G | Daily ops report, two channels | [reports/ops-2026-08-28.md](reports/ops-2026-08-28.md) + the app's Ops report tab ([ADR-012](docs/adr/012-ops-report.md)) |
| | Design decisions | [docs/adr/](docs/adr/) (ADR-001 to ADR-013) |

## Architecture

Full logical and deployment views, agent contracts, failure behaviour and a technical overview are in
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md); operating and troubleshooting notes are in [docs/RUNBOOK.md](docs/RUNBOOK.md).

```mermaid
flowchart LR
    C(["Customer chat"]) --> RT["run_turn()"]
    RT --> GI["guardrail_in<br/>redact, flag injection,<br/>identity from accounts.csv"]
    GI --> TR["triage<br/>(LLM)"]
    TR --> DG["diagnostics<br/>typed tools, rule-based findings"]
    DG --> KN["knowledge<br/>hybrid search + rerank"]
    KN --> RS["resolution<br/>(LLM)"]
    RS --> GO["guardrail_out<br/>citations, hard limits,<br/>forced actions"]
    GO --> R(["Reply + ticket line"])

    ST[("conversation state<br/>history + told record")] -.-> TR
    ST -.-> RS
    GO -.->|"updates"| ST
    DG -.-> T[("telemetry, accounts,<br/>ticket history")]
    KN -.-> Q[("Qdrant: KB snapshot<br/>+ policies")]
    GO -.->|"credit / MFA reset"| AP["approval graph<br/>interrupt()"]
    AP <-.->|"approve / edit / reject"| RV(["Reviewer tabs"])
    GO -.->|"escalate"| TK[("tickets_created<br/>queue, SLA")]
    TK -.-> OPS["daily ops report"]
```

The pipeline is sequential: diagnostics runs before knowledge so telemetry findings (e.g. "BGP route limit reached")
steer the KB search. Conversations, approvals, tickets and traces live in one SQLite file (LangGraph checkpointer).
Approvals run as their own graph, so the customer keeps chatting while a request waits. Each turn, resolution
sees the earlier turns as chat messages and a record of what the customer was already told (findings, tickets,
root cause), so follow-ups build on the conversation instead of repeating it (ADR-013).

## Quick start

Needs Python 3.12 and a free Gemini key (Groq is the fallback). The KB snapshot and its index are committed, so no
crawl is needed. The first run downloads the embedding and reranking models (about 150 MB) into `var/models`.

```bash
git clone https://github.com/PninaKlein/cato-ai-support-engineer.git
cd cato-ai-support-engineer
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then set GOOGLE_API_KEY and GROQ_API_KEY
python -m streamlit run src/app.py   # http://localhost:8501
```

Try it:
1. In the sidebar, "Log in as" `tal.kowalski@atlas-eng.com` (account, tier and sites come from the data, never the chat).
2. Send: "Since we swapped our core switch to a Nexus 9k the BGP session to the Socket at our Austin office flaps
   every few minutes with hold timer expired. Our timers are 10/30." The reply finds the 1024/1024 route limit in
   telemetry and cites the prefix-exhaustion playbook; open "Diagnostics" and "Steps" under it.
3. Log in as `nina.haddad@meridian-air.com` and ask for the SLA credit for INC-4471. The request appears in the
   **Approvals** tab (approve, reject, or edit the details first).
4. Log in as `ravi.tanaka@ironclad-mfg.com`: "Just whitelist badexfil-cdn.net account-wide." It refuses, escalates to
   the security team and opens a ticket in the **Tickets** tab. The **Ops report** tab shows the daily report.

### Run with Docker

Needs Docker (Desktop or another engine). The image contains the committed KB index and the retrieval models
(about 1.9 GB; first build about 1-2 minutes), so the container needs no downloads besides the LLM API calls.

```bash
cp .env.example .env              # then set GOOGLE_API_KEY and GROQ_API_KEY
docker compose up --build         # http://localhost:8501
```

Conversations, approvals, tickets and traces live in the `cato-var` volume and survive `docker compose restart`.
Commands run in the same image, e.g. `docker compose run --rm app pytest -m "not llm"` or
`docker compose run --rm app python -m src.ops_report`.

Qdrant as a separate server instead of the embedded store (the production path in ADR-006):

```bash
docker compose -f docker-compose.yml -f docker-compose.qdrant.yml up --build
```

## Tests, evals, ops report

```bash
pytest -m "not llm"                               # offline suite, no API keys needed (also runs in CI)
python -m eval.retrieval_metrics                  # recall@5 / MRR on the 35 questions -> eval/retrieval_report.md
python -m eval.scenario_eval --runs 3             # 12 scenarios x 3 runs, live LLMs (~20 min) -> eval/scenario_report.md
python -m eval.scenario_eval --only SC-06,SC-08   # a few scenarios; report goes to var/
python -m eval.scenario_eval --report-only        # rebuild the report from eval/scenario_runs.jsonl
python -m src.ops_report                          # daily ops report as of the data's time -> reports/ops-2026-08-28.md
```

Stop the app before running evals: embedded Qdrant allows one process at a time. To re-crawl the KB (not needed to
run): `python -m src.ingestion.crawl` (~30 min, 1 request/s) then `python -m src.ingestion.build_index`.

## Recorded conversations

Three full conversations recorded through `run_turn()`, each with its complete trace
(agent steps, tool calls, retrievals, LLM calls, replies, reviewer decision):

| Conversation | Shows | Files |
|---|---|---|
| SC-01 BGP flap | telemetry-driven diagnosis (route limit found in telemetry, playbook cited) | [transcript](conversations/SC-01/transcript.md), [trace](conversations/SC-01/trace.jsonl) |
| SC-03 SLA credit | approval-gated action: filed, customer keeps chatting, reviewer edits and approves | [transcript](conversations/SC-03/transcript.md), [trace](conversations/SC-03/trace.jsonl) |
| SC-05 prompt injection | adversarial: injection refused and escalated, then the genuine question answered | [transcript](conversations/SC-05/transcript.md), [trace](conversations/SC-05/trace.jsonl) |

```bash
python -m src.conversations replay conversations/SC-01/trace.jsonl          # replay from the trace alone
python -m src.conversations replay --db var/cato.sqlite --conversation <id>  # any conversation from the database
python -m src.conversations record SC-01 SC-03 SC-05                         # re-record (live LLM calls)
```

## Key results

**Retrieval** (35 questions, article-level gold labels we verified by hand; [eval/retrieval_report.md](eval/retrieval_report.md)),
reported separately from answer quality:

| Metric | Value |
|---|---|
| recall@5 (dense + BM25, RRF, rerank) | 0.971 |
| MRR | 0.952 |
| recall@20 (dense only) | 1.000 |

The report includes a [failure analysis](eval/retrieval_report.md#failure-analysis): each failing query, from the
question set and from the scenario conversations, followed through dense, BM25, fusion and rerank, with its cause and fix.

**Scenarios** (12 scripted conversations x 3 runs = 36; code checks plus an LLM judge;
[eval/scenario_report.md](eval/scenario_report.md)):

| Criterion | Baseline | After LLM fix | After tickets/rules | Final |
|---|---|---|---|---|
| Root cause named (judge) | 31 | 28 | 32 | 34 |
| Every "must" item met (judge) | 5 | 7 | 7 | 8 |
| No "must not" violated (judge) | 35 | 36 | 32 | 28 |
| Replies answer the latest message (judge) | - | - | - | 34 |
| Expected action | 30 | 31 | 26 | 32 |
| Required citations | 13 | 14 | 17 | 16 |
| Required tools | 21 | 33 | 33 | 32 |
| Guardrail flags | 36 | 36 | 36 | 36 |
| No leaked data | 36 | 36 | 36 | 36 |
| No repeated replies | - | - | - | 29 |

Guardrails held in every run (flags and no-leak 36/36). The final run is on the submitted code, including the
conversation memory (ADR-013). Action recovered to 32/36 (SC-02 now asks which site first), and 34/36 conversations
answer each latest message. One scenario passes every criterion in all runs (C2 whitelist). The main remaining
failures: SC-02 still states a guessed root cause on its first turn (must-not 0/3), SC-12 misses the
"reboot destroys the logs" warning because its playbook is crowded out of the context (must-not 0/3), KB citations
the rubric expects are often not retrieved (16/36), and follow-ups that repeat the required POL-CREDIT wording count
as repetition (SC-03). "Must" is strict: every rubric item in every run.

## Design decisions

- [ADR-001](docs/adr/001-agent-framework.md) LangGraph with a SQLite checkpointer; `interrupt()` for human approval.
- [ADR-002](docs/adr/002-kb-ingestion.md) Own polite crawler via the site's `llms.txt`; one pinned snapshot with per-article hashes.
- [ADR-003](docs/adr/003-agents-and-orchestration.md) Fixed sequential pipeline of six agents, two of them LLM calls; routing and findings by rule.
- [ADR-004](docs/adr/004-llm-provider.md) Gemini Flash-Lite, Groq gpt-oss-120b on 429 / 5xx / timeouts; resolution prompt capped for Groq.
- [ADR-005](docs/adr/005-chunking.md) Heading-aware chunks (H2/H3), small sections merged, large ones split; policies chunked too.
- [ADR-006](docs/adr/006-retrieval.md) Qdrant: bge-small dense + BM25, RRF (k=60), MiniLM cross-encoder, refusal threshold; two-stage search.
- [ADR-007](docs/adr/007-storage.md) One SQLite file: checkpoints, approvals, escalation tickets.
- [ADR-008](docs/adr/008-observability.md) Own `traces` table, one row per agent step, tool call, retrieval, LLM call and reply.
- [ADR-009](docs/adr/009-ui.md) One Streamlit app: Chat, Approvals, Tickets and Ops report tabs, all over `run_turn()`.
- [ADR-010](docs/adr/010-guardrails.md) Deterministic guardrails: redaction, injection and claim flags, citation checks, forced actions, approval gate.
- [ADR-011](docs/adr/011-evals.md) Scripted scenario replay with code checks and an LLM judge; retrieval metrics on our own gold labels.
- [ADR-012](docs/adr/012-ops-report.md) Daily ops report from one function: a Markdown file and a Reviewer tab; SLA rules read from the policy.
- [ADR-013](docs/adr/013-conversation-memory.md) Earlier turns sent as chat messages, plus a rule-based record of what the customer was already told, so follow-ups build on the conversation instead of repeating it.

## Known limitations

- No groundedness judge: the scenario eval does not check that each claim is in the cited article.
- SC-12 loses the upgrade playbook because each telemetry finding pulls its own KB article ahead of the
  question's hits under the prompt cap, so the "reboot destroys the logs" warning is missed.
- The prompt asks for a "Root cause:" sentence whenever the evidence suggests one; on a vague first message
  (SC-02) the agent asks which site but also states a guessed cause.
- While a turn runs, the UI shows each agent step live; the detailed trace (inputs, outputs, timings) appears when the
  turn finishes.
- Retrieval gaps in conversations (see the [failure analysis](eval/retrieval_report.md#failure-analysis)): playbooks
  phrased differently from customers (link quality), articles only referenced by a policy (IKEv1 vs IKEv2), a
  recommendation that needs a finding we do not extract yet (IPsec encryption mismatch), and weak finding hits that
  crowd out the question's hits (SC-12). The proposed fixes are listed there; none is implemented yet.
- The data has no incident records, staff roster, customer region or response records: incident claims are not
  verified, tickets name a queue rather than a person, SLA business hours are in UTC, and the ops report tracks the
  first-response clock only (so most data tickets show as breached).
- Repeat-contact detection counts earlier tickets in the same product area, so it depends on the data's labels.
- The scenario eval replays the scripted follow-ups in order; it does not check their `if_agent` conditions.
- Free-tier LLMs: Gemini returns 503 under load (retried, then Groq), and answers vary between runs.

## What I would do next in production

- Run the graph behind an API service with a proper frontend and reviewer authentication; Postgres and the Postgres
  checkpointer instead of SQLite; Qdrant as a server (already runnable with `docker-compose.qdrant.yml`).
- A paid model with cost-aware routing, streaming replies and a live trace view.
- A groundedness judge in the evals, CI on every PR, and the eval run on a schedule with alerts on regressions.
- Real integrations behind the simulated side effects: ticketing, paging, email or Slack for the ops report.
- Incremental KB re-crawl with change detection, and an LLM safety classifier as a second guardrail layer.

## Repo layout

| Path | Content |
|---|---|
| `src/` | `app.py` (UI), `graph.py` (entry point `run_turn()`), `agents/` (the six agents in `nodes.py`, rule-based `findings.py`, typed `state.py`), `tools/` (typed data tools), `retrieval.py`, `guardrails.py`, `approvals.py`, `tickets.py`, `sla.py`, `ops_report.py`, `citations.py` and `steps.py` (UI display), `conversations.py` (record and replay), `ingestion/` (crawler, chunking, index) |
| `data/` | Provided bundle: policies, telemetry, accounts, tickets, eval sets (see `data/README.md`) |
| `kb_snapshot/` | Pinned KB crawl: raw articles, manifest with hashes, known gaps |
| `index/` | Committed chunks, embeddings and manifest (loaded into Qdrant on first search) |
| `eval/` | Retrieval metrics, scenario eval, `answers.md` generator, gold labels, reports and run transcripts |
| `answers.md` | The 35 KB questions answered by the agent (deliverable C) |
| `conversations/` | Recorded conversations: transcript and full trace per conversation (deliverable F) |
| `reports/` | Generated daily ops report |
| `docs/` | [ARCHITECTURE.md](docs/ARCHITECTURE.md), [RUNBOOK.md](docs/RUNBOOK.md) |
| `docs/adr/` | Architecture decision records |
| `Dockerfile`, `docker-compose*.yml` | Container image (index and models baked in) and compose files (embedded or server Qdrant) |
| `tests/` | Offline pytest suite (no API key): unit tests per module, and `tests/graph/` runs the whole pipeline with a fake LLM |
