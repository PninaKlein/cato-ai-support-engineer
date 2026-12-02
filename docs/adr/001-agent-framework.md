# ADR-001: Agent framework

- **Status:** Accepted
- **Date:** 2026-12-02

## Context
The brief needs a multi-agent conversation whose state (and pending approvals) survives a server restart, and that pauses for human approve / edit / reject.

## Options considered
1. **LangGraph**: explicit graph, built-in checkpointer (SQLite) and `interrupt()` for human-in-the-loop / one more framework to learn.
2. **Plain Python + own state store**: no dependency / we would rebuild persistence and resume-after-approval ourselves.
3. **CrewAI / AutoGen**: fast to start / role-play style, less control over state and persistence.

## Decision
LangGraph with the SQLite checkpointer.

## Why
- Persistence across restarts and pause/resume for approvals are built in, two hard brief requirements.
- The graph is explicit, so every step is easy to trace and explain.

## Consequences
Conversation state lives in the checkpointer keyed by `thread_id` (= conversation id). Production would swap SQLite for the Postgres checkpointer.
