# ADR-003: Agents and orchestration

- **Status:** Accepted
- **Date:** 2026-12-02

## Context
The brief asks for at least three specialised agents with typed contracts, a justified orchestration pattern, and defined behaviour under partial failure. Free-tier LLM quota (ADR-004) limits calls per turn.

## Options considered
1. **Fixed pipeline graph**: predictable, cheap, easy to trace / less flexible routing.
2. **LLM supervisor routing**: flexible / more LLM calls, harder to predict and test.
3. **Single tool-calling agent**: simplest / fails the "3 specialised agents" requirement.

## Decision
A fixed LangGraph pipeline per customer turn:
`guardrail_in → triage → diagnostics → knowledge → resolution → guardrail_out`.

| Agent | Does | LLM? |
|---|---|---|
| guardrail_in | redact secrets, flag injection, load identity from accounts.csv | no |
| triage | intent, priority, product area, site, scoping needed? | yes |
| diagnostics | picks and calls telemetry tools for the intent/site; states findings by rule | no |
| knowledge | hybrid retrieval over KB + policies (query: message + triage summary + findings) | no |
| resolution | drafts the cited reply and chooses the action | yes |
| guardrail_out | citation check, hard limits, redaction | no |

Approval-gated actions (credits, MFA resets, verdict overrides) do not pause the conversation: resolution files the request, which runs as its own small graph (thread id = approval id) that waits in `interrupt()` until a reviewer approves, edits or rejects. The customer keeps getting answers meanwhile, as the brief requires.

Each agent has pydantic input/output models. Failure mode: a failed tool or retrieval returns a typed error; resolution then says what it could not check instead of guessing.

Knowledge runs after diagnostics, not in parallel, so telemetry findings (e.g. BGP route limit reached) steer the search; the customer rarely names the root cause. The tools take milliseconds, so this costs almost no latency.

## Why
- At most 2 LLM calls per turn fits free-tier limits.
- Deterministic agents are testable without an LLM and every step is traceable.

## Consequences
Routing is rule-based (intent → tools). The site is resolved by rule too: the one named in the message (if the customer owns it), else the previous turn's, else the account's only site. Diagnostics always reads the ticket history (subjects, not bodies), adds IPsec status when the site is IPsec or the message mentions IPsec/tunnel/phase, and reads events across all the account's sites when no site is resolved. A supervisor would be the next step if intents grow.
