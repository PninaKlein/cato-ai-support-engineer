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

Amendment (2026-12-05): `src/ops_report.py` has `build_ops_report(as_of)` (default `config.NOW`) and `render_markdown()`; the CLI `python -m src.ops_report` writes the file and the Reviewer page shows the same markdown in an "Ops report" tab. Clock: agent tickets and approvals are stamped with `config.NOW` (the data's time) so they live on the same clock as the data tickets; traces keep the wall clock. SLA: first-response targets, business hours and the Premium-performance exception are parsed from data/sla_policy.md; business hours are taken in UTC because the data has no customer region; at risk = `config.SLA_AT_RISK` (75%) of the target elapsed. The data records no responses, so the report tracks the first-response clock only.

## Why
The file is the archived, emailable record; the page is what a shift lead checks live. Neither needs credentials.

## Consequences
Production: schedule it and push it by email or Slack.
