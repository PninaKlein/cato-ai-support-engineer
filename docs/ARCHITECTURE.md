# Architecture

A conversational support agent for Cato Networks: one Streamlit app over a LangGraph pipeline of six agents, grounded
in a pinned snapshot of the public Cato knowledge base, internal policies and synthetic telemetry. This document
covers the logical and deployment views, agent contracts, state, failure behaviour and a technical overview of each
part. Decisions and their trade-offs are in [docs/adr/](adr/); how to run and operate it is in
[RUNBOOK.md](RUNBOOK.md); the quick start is in the [README](../README.md).

## Logical view

```mermaid
flowchart TB
    subgraph UI["Streamlit app (src/app.py)"]
        CH["Chat tab"]
        RV["Reviewer tabs:<br/>Approvals, Tickets, Ops report"]
    end

    CH -->|"run_turn(conversation, email, message)"| GI

    subgraph TURN["Conversation graph: one run per customer turn (src/graph.py)"]
        GI["guardrail_in<br/>redact, flag, identify"] --> TR["triage (LLM)"]
        TR --> DG["diagnostics<br/>tools + rule-based findings"]
        DG --> KN["knowledge<br/>two-stage retrieval"]
        KN --> RS["resolution (LLM)"]
        RS --> GO["guardrail_out<br/>citations, hard limits,<br/>approval, ticket"]
    end

    GO -->|"reply + ticket line"| CH

    subgraph TOOLS["Typed tools (src/tools/)"]
        T1["accounts, ticket history"]
        T2["site status, link quality, events,<br/>BGP, IPsec, client diagnostics"]
    end
    GI --> T1
    DG --> T1
    DG --> T2
    T1 -.-> D1[("data/tickets")]
    T2 -.-> D2[("data/telemetry")]

    subgraph RET["Retrieval (src/retrieval.py)"]
        Q[("Qdrant: dense + BM25<br/>KB snapshot + policies")]
        RR["cross-encoder rerank"]
    end
    KN --> Q --> RR

    subgraph STORE["SQLite (one file)"]
        CP[("checkpoints:<br/>history, told, site, area")]
        AT[("approvals")]
        TK[("tickets_created")]
        TRC[("traces")]
    end
    CP -.->|"history, told"| TR
    CP -.->|"history, told"| RS
    GO -.->|"saves turn"| CP
    GO -->|"credit / MFA reset"| AG["approval graph<br/>interrupt() until decided"]
    AG <-.-> AT
    RV <-->|"approve / edit / reject"| AG
    GO -->|"escalate"| TK
    GO -.->|"each step, tool, search,<br/>LLM call is traced"| TRC
    TK --> OPS["ops report<br/>(src/ops_report.py)"]
    AT --> OPS
    OPS --> RV
```

Six agents run in a fixed order for every customer turn ([ADR-003](adr/003-agents-and-orchestration.md)); two of them
call an LLM. Diagnostics runs before knowledge so that telemetry findings steer the KB search. Approvals run in their
own small graph, so a pending credit or MFA request never blocks the chat.

### Agent contracts

All inputs and outputs are pydantic models in [src/agents/state.py](../src/agents/state.py).

| Agent | Reads | Writes (typed) | Tools | LLM | On failure |
|---|---|---|---|---|---|
| guardrail_in | message, requester email | `turn`, `identity: Identity \| None`, `flags`; resets per-turn fields | `find_account_by_email` | no | unknown email → `identity=None`, no telemetry for that turn |
| triage | message, last 4 messages, the account's sites, flags | `triage: Triage` (area, priority, site, needs scoping, summary); `site_id`, `product_area` carried by rule | `list_sites` | yes | LLM error → default triage (`other`, P3, needs scoping), recorded in `errors` |
| diagnostics | triage, sites, carried site and area | `diagnostics: Diagnostics` (evidence, findings, history, note) | ticket history, site status, link quality, events, BGP, IPsec, client diagnostics | no | each tool returns a typed `ToolResult`; a failed or timed-out tool is evidence with `ok=false`, not an exception |
| knowledge | message, triage summary, findings, flags | `knowledge: Knowledge` (status ok / below_threshold / unavailable, hits, excerpts) | `retrieval.search`, `retrieval.document` | no | any retrieval error → `status="unavailable"`; resolution is told the KB could not be checked |
| resolution | all of the above, last 6 messages as chat turns, `told` memory | `resolution: Resolution` (reply, action, citations, approval request) | none | yes | both LLMs fail → fixed reply "passed to a support engineer", action `escalate_human` |
| guardrail_out | resolution, evidence, excerpts, flags, `told` | final reply and action, `approval_id`, `ticket_id`, updated `told`, agent message in `history` | approvals, tickets (code, not LLM) | no | rules only; replaces the reply rather than failing |

## One turn

```mermaid
sequenceDiagram
    actor C as Customer
    participant G as run_turn / graph
    participant L as LLM (Gemini, Groq fallback)
    participant T as Tools
    participant K as Retrieval
    participant S as SQLite
    C->>G: message
    G->>G: redact secrets (before anything is stored)
    G->>S: load conversation (history, told, site, area)
    G->>T: identify requester (accounts.csv)
    G->>L: triage (message + recent turns)
    G->>T: telemetry and ticket history for the site
    G->>K: search: question + one per finding (+ pinned policy)
    G->>L: resolution (chat turns + evidence + told)
    G->>G: guardrail_out: citations, leaks, forced actions
    alt credit or MFA reset
        G->>S: file approval (waits in its own graph)
    else escalation
        G->>S: open or move ticket (+ simulated Sev-1 page)
    end
    G->>S: save state, trace every step
    G-->>C: reply (+ ticket line)
```

## State and persistence

One SQLite file holds everything ([ADR-007](adr/007-storage.md)):

| Where | What | Kept |
|---|---|---|
| LangGraph checkpoints (thread = conversation id) | `history` of all messages; `told` (findings reported, tickets acknowledged, root cause, sources, notices); resolved site and area | across turns and restarts |
| same checkpoint, reset by guardrail_in each turn | flags, triage, diagnostics, knowledge, resolution, errors, approval and ticket ids | one turn |
| `approvals` + approval-graph checkpoints (thread = approval id) | request, original and edited payload, status, reviewer, timestamps | until decided; survives restarts |
| `tickets_created` | escalation tickets: queue, severity, evidence, status | open until closed |
| `traces` | one row per agent step, tool call, retrieval, LLM call, reply and reviewer decision | permanent |

A reviewer's decision resumes the approval graph from its checkpoint, so it works after a server restart
(`test_decision_after_restart_resumes_the_graph`). Each turn, resolution also reads this conversation's requests and
their status, so the customer is told the outcome (`test_the_next_turn_knows_the_approval_outcome`). Agent tickets and approvals are stamped with the data's frozen time
(`config.NOW`); traces keep the wall clock ([ADR-012](adr/012-ops-report.md)).

How earlier turns are used ([ADR-013](adr/013-conversation-memory.md)): resolution receives the last six messages as
chat turns and a `conversation_memory` with what the customer was already told and which findings are new; triage
reads the last four messages. guardrail_out updates `told` from the final reply, so follow-ups build on the
conversation instead of repeating it.

## Partial failure

| What fails | What happens | What the customer sees | Test |
|---|---|---|---|
| Gemini 5xx (e.g. 503) | retried twice (2 s, 4 s), then Groq | a normal reply; the trace records retries and fallback | `test_503_is_retried_then_falls_back` |
| Gemini 429 or timeout | Groq at once | a normal reply | `test_rate_limit_and_timeout_fall_back_at_once` |
| Bad key / bad request | no fallback; the step fails | see the next two rows | `test_other_errors_do_not_fall_back` |
| Triage LLM fails | default triage (`other`, P3, needs scoping) | a scoping question or a cautious answer | `test_triage_failure_falls_back_to_a_safe_default` |
| Resolution LLM fails (both providers) | fixed reply, `escalate_human`, ticket opened | "I've passed your request to a support engineer" + ticket line | `test_llm_failure_degrades_to_escalation` |
| A telemetry tool errors or times out (5 s) | typed `ToolResult` with an error code; the evidence entry has `ok: false` and the error, and cannot be cited | an answer from the remaining evidence; the failed check is visible in the trace | `test_slow_tool_returns_timeout`, `test_bad_args_return_invalid_args` |
| Retrieval / index unavailable | `knowledge.status = "unavailable"` | answer from telemetry if possible, otherwise an offer to escalate | `test_search_failure_is_reported` |
| KB does not cover the question (rerank score below −3.0) | `status = "below_threshold"` | "the knowledge base doesn't cover this", offer of a human | `test_below_threshold_reaches_resolution` |
| Reply cites nothing it was given | citation dropped; an uncited `auto_resolve` is replaced | "couldn't confirm this … passed to a support engineer" | `test_uncited_answer_is_replaced` |
| Reply contains another account's data or prompt text | reply replaced | "passed to a support engineer" | `test_other_account_data_and_prompt_are_blocked` |

## Deployment view

```mermaid
flowchart LR
    subgraph NOW["Today (built)"]
        direction TB
        DEV["Laptop: venv<br/>streamlit run src/app.py"]
        subgraph DC["docker compose"]
            APP["app container<br/>index + models baked in"]
            VOL[("cato-var volume<br/>SQLite, embedded Qdrant")]
            QS[("Qdrant server<br/>(override file)")]
        end
        APP --- VOL
        APP -.->|"QDRANT_URL"| QS
    end
    LLM["Gemini API<br/>Groq API (fallback)"]
    DEV --> LLM
    APP --> LLM

    subgraph PROD["Production target (not built)"]
        direction TB
        FE["Web frontend<br/>+ reviewer login"]
        API["API service<br/>(the same graph)"]
        PG[("Postgres<br/>+ Postgres checkpointer")]
        QC[("Qdrant cluster")]
        SCH["Scheduler: ops report,<br/>re-crawl, evals"]
        MSG["Email / Slack"]
        FE --> API --> PG
        API --> QC
        SCH --> API
        SCH --> MSG
    end
```

Today everything runs on one machine: either a local virtual environment or one container (with an optional Qdrant
server). The only network calls are to the LLM APIs. The production target keeps the same graph and code paths and
replaces the parts the ADRs name as production steps: Postgres instead of SQLite (ADR-007), a Qdrant server
(ADR-006, already runnable), an API with a real frontend and reviewer authentication (ADR-009), a paid model with
cost-aware routing (ADR-004), and a scheduled ops report pushed by email or Slack (ADR-012).

## Technical overview

**Ingestion** ([ADR-002](adr/002-kb-ingestion.md), [ADR-005](adr/005-chunking.md)). A polite crawler (robots.txt,
1 request/s, identified User-Agent) fetched 1,536 English articles via the site's `llms.txt` on 2026-12-01; the
snapshot and a manifest with per-article hashes are committed in `kb_snapshot/`. Articles and the six policy documents (the
five in `data/policies/` plus `sla_policy.md` as POL-SLA) are chunked on H2/H3 headings (small sections merged, large ones split), each chunk prefixed with `title > section`:
10,687 chunks. Chunks and embeddings are committed in `index/` and loaded into Qdrant on first use.

**Retrieval** ([ADR-006](adr/006-retrieval.md)). Dense (`BAAI/bge-small-en-v1.5`) and BM25 vectors in one Qdrant
collection; the top 20 of each are fused with reciprocal rank fusion (k = 60) and reranked by a cross-encoder
(MiniLM); the top 5 are kept. A best rerank score below −3.0 means the KB does not cover the question. In a
conversation, retrieval runs in two stages: one search for the customer's question and one per telemetry finding
(e.g. "BGP route limit reached"), whose top article goes first; POL-SEC or POL-CRED is always added when a security
signal or a pasted credential is present. Measured on the 35 questions, separately from answer quality
([eval/retrieval_report.md](../eval/retrieval_report.md)): **recall@5 0.971, MRR 0.952**, dense-only recall@20 1.000.
Its [failure analysis](../eval/retrieval_report.md#failure-analysis) follows every failing query, from the question set
and from the scenario conversations, through each stage, and names the cause and a fix.

**Guardrails** ([ADR-010](adr/010-guardrails.md)). All in code: credentials are redacted before the message is stored
and again in every trace row; injection, tier and authority claims are flagged; identity and tier come only from
`accounts.csv`; every citation must be a source fetched in the same turn; replies with another account's data or
prompt text are replaced; credits and MFA resets only go through the approval gate (an unverified MFA request is filed
as `verified: false` and refused to the customer); verdict overrides escalate to the security team; a third contact
about the same site and area is escalated.

**Conversation memory** ([ADR-013](adr/013-conversation-memory.md)). Earlier turns as chat messages plus a rule-based
record of what was already said; see "State and persistence".

**Observability** ([ADR-008](adr/008-observability.md)). One `traces` row per agent step, tool call, retrieval, LLM
call (prompt, chat history, parsed output, model, retries, fallback), reply and reviewer decision. The UI shows them
per reply as a nested Steps list; `python -m src.conversations replay` rebuilds a whole conversation from its trace.

**Evals** ([ADR-011](adr/011-evals.md)). Retrieval metrics on our own hand-verified gold labels; the 12 scenarios
replayed with their scripted follow-ups and graded by code checks plus an LLM judge
([eval/scenario_report.md](../eval/scenario_report.md), with a progress table and known limitations); the 35
questions answered through the chat's code path ([answers.md](../answers.md)); three recorded conversations with
traces ([conversations/](../conversations/)); and an offline test suite that needs no API key.

**Ops report** ([ADR-012](adr/012-ops-report.md)). One function builds the daily report (queue, first-response SLA
from `data/sla_policy.md`, escalations with reasons, pending approvals) and renders it to `reports/ops-<date>.md` and
the Reviewer page.
