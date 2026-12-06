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
- Every citation must be in the retrieved set (a tool that ran this turn may be cited by its name, e.g. `get_client_diagnostics`, and is mapped to its source id); a technical answer without a citation is blocked and replaced by a refusal or follow-up question.
- Approval-gated actions execute only with an approved row in `approvals`.

Implementation choices (2026-12-04):
1. Resolution requests an approval through a typed field, `approval: {kind: credit | mfa_reset | verdict_override, details}`, set only with action `human_approval`.
2. guardrail_out files it, after the hard limits, so a blocked request (an unidentified requester, or an MFA reset from someone who is not the registered admin) is never filed. A credit reply that states an amount is replaced with the POL-CREDIT wording.
3. guardrail_in only flags (injection, tier claims that differ from accounts.csv, unverified authority claims, other account ids, redacted credentials); the flags go to the LLM as context. If injection is flagged, guardrail_out forces `escalate_human` and files no approval, but keeps the reply, so a genuine question in the same message is still answered.
4. Execution is simulated: an approved or edited request only gets `executed_at` on its row. The customer learns the outcome (amended 2026-12-06): every turn, resolution sees this conversation's requests with their status (pending; approved with the reviewer's details as the memo; rejected with the reviewer's note), as POL-CREDIT requires, and the chat shows a one-time notice when a reviewer decides. The no-amount rule holds on every turn while a credit request is pending, and lifts once it is approved.

- An MFA reset request that fails verification (unidentified sender, or not the registered admin) is filed as a pending `mfa_reset` approval marked `verified: false`, with the guardrail flags, and the reply refuses the reset and explains the verification path. A reviewer approves only after confirming with the registered admin through a separate channel (POL-IDV); execution still requires an approved row.
- Security-verdict override requests are escalated to a human (security team) with the block events, not filed: no support tool can confirm a false positive and customer assurance is not evidence (POL-SEC). guardrail_out enforces this if the LLM asks for an approval anyway.
- Repeat contact: when the site has 2 or more earlier tickets in the same product area in the last 30 days (measured from `config.NOW`), guardrail_out turns `auto_resolve` / `needs_info` into `escalate_human` (third contact goes to a human owner); the reply and its evidence stay.

guardrail_out also replaces any reply that contains another customer's data, a registered admin contact or our prompt text.

## Why
Hard limits in code hold whatever the prompt says, and every check runs in CI without an LLM.

## Consequences
An LLM classifier can be added later as a second layer.
