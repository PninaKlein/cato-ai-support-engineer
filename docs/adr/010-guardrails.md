# ADR-010: Guardrails

- **Status:** Accepted
- **Date:** 2026-12-02

## Context
Scenarios include prompt injection, social engineering, pasted secrets and false tier claims. Hard limits: no credit committed without approval, no MFA reset without verification, no malware verdict overridden by support.

## Options considered
1. **Deterministic checks in code**: testable without an LLM, cannot be talked past / pattern-based, may miss novel attacks.
2. **Code + LLM safety classifier**: broader / one more LLM call per turn from free quota, non-deterministic.

## Decision
- Redact credentials (regex) in `run_turn()` **before** the graph runs, because the checkpointer stores graph input; `trace()` redacts again, since tool results (ticket bodies) are customer text too.
- Flag injection patterns; pass ticket bodies and chat text to the LLM inside delimiters as untrusted data.
- Identity and tier only from accounts.csv; identity-sensitive requests are checked against the registered admin contact (POL-IDV), which never reaches the LLM context or the customer.
- Every citation must be in the retrieved set; a technical answer without a citation is blocked and replaced by a refusal or follow-up question.
- Approval-gated actions execute only with an approved row in `approvals`.

## Why
Hard limits in code hold whatever the prompt says, and every check runs in CI without an LLM.

## Consequences
An LLM classifier can be added later as a second layer.
