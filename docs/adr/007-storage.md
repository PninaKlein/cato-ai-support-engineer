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

Amendment (2026-12-05): `tickets_created` (id T-0001…, account, site, conversation, queue, severity, summary, evidence = findings, ticket history and citations, status, created_at) is written by guardrail_out in code whenever the final action is `escalate_human` or `escalate_sev1`. Queue, first match: an injection, authority-claim or other-account flag, security events, the security area or a verdict-override request → security; `escalate_sev1` → sev1_oncall (page simulated as a trace row); billing area → billing; else tier2_support. On creation, code appends "I've passed this to our <team> (reference T-…); we'll update you <cadence>", with the cadence read from data/sla_policy.md's "Update cadence" for the ticket priority (escalate_sev1 = P1, otherwise the triage priority); team names are customer-facing (support, billing, on-call engineers, security) and the Sev-1 page is not mentioned. A ticket opened because a guardrail flagged the message (injection, an authority claim, another account) is not mentioned to the sender, in that turn or any later one (amended 2026-12-06). One ticket per conversation: an open ticket is reused, and moved up to security or sev1_oncall (logged as a trace row; sev1 pages) when a later turn needs a higher queue, and a pending approval of the same kind in the same conversation is not filed twice.

## Why
Restart-safety is what the brief tests, and SQLite gives it with no extra service.

## Consequences
Postgres (and the Postgres checkpointer) is the production path; the table layout stays the same.
