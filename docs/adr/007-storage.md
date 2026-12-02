# ADR-007: Storage and state

- **Status:** Accepted
- **Date:** 2026-12-02

## Context
Conversations, tool results and pending approvals must survive a server restart, and an approval granted after a restart must resume the right conversation.

## Options considered
1. **One SQLite file**: zero setup, restart-safe, LangGraph checkpointer supports it / single writer, single machine.
2. **Postgres in Docker**: production-like, concurrent / more setup for the time available.

## Decision
One SQLite file (path in config) holds:
- the LangGraph checkpointer (conversation graphs and approval graphs, ADR-003);
- `approvals`: id, conversation_id, action, payload, status (pending / approved / edited / rejected), reviewer, timestamps;
- `tickets_created`: tickets and Sev-1 pages the agent opened (simulated side effects).

## Why
Restart-safety is what the brief tests, and SQLite gives it with no extra service.

## Consequences
Postgres (and the Postgres checkpointer) is the production path; the table layout stays the same.
