# ADR-012: Daily operations report

- **Status:** Accepted
- **Date:** 2026-12-02

## Context
The brief asks for a daily report (queue, SLA status, escalations, pending approvals) generated from conversation and ticket state, delivered through at least two channels, with the combination justified.

## Options considered
1. **Markdown file + Reviewer page**: no external accounts / no push notification.
2. **Markdown + Slack webhook**: real push channel / needs a workspace and a webhook secret.

## Decision
One function builds the report from tickets, approvals and traces (SLA from data/sla_policy.md, "now" from config). It writes `reports/ops-<date>.md` and renders the same content on the Reviewer page.

## Why
The file is the archived, emailable record; the page is what a shift lead checks live. Neither needs credentials.

## Consequences
Production: schedule it and push it by email or Slack.
