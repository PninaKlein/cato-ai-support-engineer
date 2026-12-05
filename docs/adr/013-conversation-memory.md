# ADR-013: Conversation memory

- **Status:** Accepted
- **Date:** 2026-12-05

## Context
Recorded conversations were repetitive: every turn re-ran triage, telemetry and search, and the prompt's rules (state the root cause, acknowledge tickets, quote findings) applied on every turn, so the agent restated its turn-1 answer. Only resolution saw earlier turns, as a short JSON field buried in the context; triage and search saw only the latest message, so short follow-ups ("is that a problem?") drifted.

## Options considered
1. **Chat turns + a rule-based record of what was said**: earlier turns as real chat messages, and a `told` record (findings reported, tickets acknowledged, root cause given, sources cited) kept in the conversation state / deterministic, no extra LLM call, but only tracks what we choose to track.
2. **LLM-written running summary**: flexible / one more LLM call per turn from the free quota, not deterministic.
3. **Carry the previous turn's evidence forward**: fewer re-fetches / stale telemetry could be cited as current.

## Decision
Option 1. Resolution receives the last six messages as chat turns (customer ones still delimited as untrusted) and a `conversation_memory` with what the customer was already told and the findings that are new this turn; the per-turn rules apply only to new items. Triage receives the last four messages so it reads follow-ups in context. guardrail_out updates `told` from the final reply (ticket ids, the "Root cause:" sentence, citations, fixed notices); a reply replaced by a guardrail does not count as telling. The fixed MFA-refusal, credit and security notices are sent in full once, then as a one-line reference.

## Why
- Fixes the repetition at its source without spending LLM quota (ADR-004).
- Deterministic and testable, like the other rules (ADR-010).

## Consequences
Each turn still re-checks telemetry, so new evidence is seen. The scenario eval gains a repetition check (code) and a "responds to the latest message" judge item (ADR-011). A summary (option 2) is the next step if conversations grow long.
