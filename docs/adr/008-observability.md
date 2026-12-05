# ADR-008: Observability (traces)

- **Status:** Accepted
- **Date:** 2026-12-02

## Context
Every agent step, tool call, retrieval and reply must be traced, keyed by conversation, replayable end to end from the trace alone, and shown in the UI.

## Options considered
1. **Own `traces` table**: lives in our SQLite file, shown directly in the reviewer view / we write the logging.
2. **LangSmith**: polished trace UI / needs an account, trace lives outside our app.
3. **Langfuse (self-hosted)**: open source / extra services in Docker.

## Decision
A `traces` table in the ADR-007 database: conversation_id, turn, step, kind (agent / tool / retrieval / llm / reply), input, output, error, latency_ms, tokens, timestamp. One small `trace()` helper writes it; secrets are redacted before writing. LangSmith tracing is optional (two environment variables), off by default so reviewers need no account. LLM rows store the system prompt, the chat history sent and the new message; a reviewer's approval decision is traced as an `approval_decision` row under the conversation that filed the request, so `python -m src.conversations replay` can rebuild a conversation from its trace alone.

## Why
- The brief wants replay from the trace alone and the trace in our UI; owning the table gives both.
- No external account needed to run or review the system.

## Consequences
No dashboards or sampling in our own table. Production: LangSmith or an OpenTelemetry export to the team's tracing backend.
