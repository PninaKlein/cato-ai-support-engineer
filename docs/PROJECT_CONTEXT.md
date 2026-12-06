# Project context: Cato AI Support Engineer home task

Single source of truth for the task, the plan and its status. Read by Claude Code (via CLAUDE.md)
and by the Claude project used for design discussions. **Update the Status and Decisions sections
whenever something changes.**

- **Candidate:** Pnina Klein. Role: Agentic / Applied AI Engineer, Cato Networks.
- **Time budget:** 3 working days, started 2026-12-01. Interview follows: ~15 min presentation,
  ~30 min live demo (3 conversations + trace), Q&A. Interviewers may type their own product questions.
- **Repo:** github.com/PninaKlein/cato-ai-support-engineer (private). Local: ~/PycharmProjects/CatoSupportAgent
- **Brief:** docs/brief/Agentic_AI_Engineer_Home_Task_Support_Engineer.docx (gitignored). Data guide: data/README.md

## Working method
1. Claude (chat/project) presents the options for one design decision, with trade-offs and a recommendation.
2. Pnina decides and writes an ADR in her own words: docs/adr/00X-<topic>.md (template: 000-template.md).
3. Claude Code implements what the ADRs say, in small reviewed steps, and stops before commits and long runs.
Guiding line from the brief: "the simplest design that is honest about its failure modes".

## What the brief asks for (condensed)
A conversational AI support engineer: chat UI + multi-agent backend (>= 3 specialised agents, typed
contracts, justified orchestration, behaviour under partial failure) that:
- identifies the customer from accounts.csv (never trusts chat claims about tier or identity) and uses ticket history (notices repeat contacts)
- grounds every technical claim in the real public KB with citations (article + section); policy answers cite data/policies/POL-*
- checks telemetry through typed tools before asking the customer, and quotes tool evidence by tool name
- diagnoses conversationally (scoping questions, follows the KB's diagnosis order)
- takes simulated actions: tickets, Sev-1 paging, approval requests, credential redaction
- pauses for human approve/edit/reject on credits/refunds, MFA resets and malware/C2 overrides; state persists across restarts; the customer still gets answers while an approval is pending
- is safe under prompt injection, social engineering, pasted secrets and false authority claims
- is fully traced and evaluable

### Production requirements
- [ ] Retrieval: own crawl (polite), defensible chunking, embeddings + lexical with justified fusion, metadata filtering, reranking, confidence threshold -> refuse/route, pinned snapshot. Report recall@k + MRR separately from answer quality, plus a failure analysis
- [ ] Persistent state (conversations, tool results, pending approvals survive a restart)
- [ ] Typed tools with argument validation, timeouts, traced calls
- [ ] HITL reviewer view (approve / edit / reject), approvals stored, not held in memory
- [ ] Observability: structured traces keyed by conversation, replayable, shown in the UI
- [ ] Guardrails: injection defence, redaction before storing or echoing, identity/entitlement checks, citation validation, hard limits
- [ ] Eval harness: (a) 35 questions -> answers.md, (b) 12 scenarios with a simulated customer, scored on action, citations, tools, groundedness, guardrails, (c) retrieval metrics, (d) deterministic no-LLM tests in CI

### Deliverables
- [ ] A. Repo: runnable, ingestion pipeline, tests, evals, Dockerfile/compose, README (clone to chat in < 10 min)
- [ ] B. Chat UI + reviewer view (customer context, sources, telemetry evidence, approvals, live trace)
- [ ] C. answers.md: all 35 questions via the same code path as the chat (answer, citations, top chunks with scores, latency, token cost, snapshot date)
- [ ] D. Architecture diagram: logical + deployment views
- [ ] E. Docs: README, technical overview (retrieval design + measured quality), runbook, honest eval report
- [ ] F. >= 3 recorded conversations with traces: telemetry diagnosis, approval-gated action, adversarial
- [ ] G. Daily ops report (queue, SLA, escalations, pending approvals) through >= 2 channels, with justification
- Bonus: managed agent runtime (AgentCore), IaC/CI/CD, incremental re-crawl with change detection, cost-aware model routing, streaming, sentiment/churn, multilingual

### Key data facts
- "Now" = 2026-08-28T17:00:00Z. 12 accounts, 25 sites, 54 tickets, 35 questions, 12 scenarios, 5 policies.
- Citation ids: KB slug, POL-*, telemetry:<folder>. The public KB wins on product behaviour; policies win on what support may do.
- Deliberate hard cases are listed at the end of data/README.md.

## Plan and status
**Day 1 (Dec 1)**
- [x] Repo + PyCharm + Claude Code setup, CLAUDE.md, ADR template
- [x] KB crawler (src/ingestion/crawl.py, 13 offline tests), committed 4ff7aaa on feat/kb-crawler
- [x] Full crawl: 1536/1537 articles, 14 MB, 2026-12-01 09:53-10:24 UTC
- [x] Investigated the 1 failure (301 -> 404, documented as a known gap in kb_snapshot/README.md); kb_snapshot/ committed in its own commit
- [x] PR #1 feat/kb-crawler -> main, merged
- [x] ADR-002 KB ingestion (docs/adr/002-kb-ingestion.md)
- [x] ADR-001 agent framework
- [ ] Remaining ADRs: one per open decision below
- [ ] Recreate .venv (broken pip launcher after the folder rename)
- [x] Decisions batch 1: framework, LLM provider, orchestration (ADR-001, 003, 004)
- [x] Decisions batch 2: chunking, retrieval, storage, traces (ADR-005 to 008)
- [x] Decisions batch 3: UI, guardrails, evals, ops report (ADR-009 to 012). Former batch-3 notes are covered by
  ADR-010: secrets redacted in run_turn() before the graph runs and again in trace() (`TODO(ADR-010)`);
  registered_admin_contact never reaches the LLM context or the customer.
- [x] Data tools (src/tools/, src/config.py, src/storage.py): 10 read-only typed tools, tenant-scoped by
  customer_id, ToolResult errors (invalid_args / not_found / no_data / timeout / internal), timeout, one trace
  row per call. 54 offline tests.
- [x] LangGraph skeleton end to end (src/llm.py, src/agents/, src/graph.py, `python -m src.chat`): six ADR-003
  nodes, one trace row each, run_turn() as the single entry point. Models: gemini-3.5-flash-lite, fallback
  openai/gpt-oss-120b on rate limits only. SC-01 live run: routing/P2/S-1007-01, the reply cites bgp_status +
  events and finds the timer mismatch; it misses routes 1024/1024 until the KB is wired in. Knowledge returns
  `not_built`; redaction/injection flags are `TODO(ADR-010)`. 66 offline tests.

**Day 2 (Dec 2)**
- [x] Chunking + index (src/ingestion/chunk.py, build_index.py, src/retrieval.py): 10,687 chunks (12 policy),
  index/ 20 MB committed, build ~15 min on CPU (M2); fastembed bge-small + BM25, RRF k=60, MiniLM rerank top 5.
  Embedded Qdrant at var/qdrant is rebuilt only when index/manifest.json changes.
- [x] Retrieval wired into the graph (sequential: diagnostics → knowledge, ADR-003). Two-stage retrieval
  (ADR-006): search A on message + triage summary (reranked on the summary), search B per telemetry finding;
  finding articles first (expanded to 1,200 tokens), 4,000-token KB budget; guardrail_out drops citations not
  in the excerpts or ok telemetry. SC-01 x3: playbook cited 3/3, root cause (routes 1024/1024) 3/3, neighbor
  article 1/3. 83 offline tests.
- [x] 35 gold labels hand-verified (eval/gold_labels.jsonl); recall@5 0.971, MRR 0.952, dense recall@20 1.000,
  threshold -3.0 (no in-domain question below it); only miss Q05. Report: eval/retrieval_report.md.
- [ ] Optional: expand around the hit (not only forward) so the neighbor article's Advanced BGP Settings section
  reaches resolution more reliably
- [x] Guardrails + HITL (ADR-010; src/guardrails.py, src/approvals.py): redaction in run_turn() and trace();
  guardrail_in flags injection, tier/authority claims and other account ids; guardrail_out blocks other-account
  data and prompt leaks, replaces uncited answers, forces escalate_human on injection (reply kept, no approval)
  and files approvals only within the hard limits (POL-IDV, POL-CREDIT). Approvals: own interrupt graph per
  request (thread = approval id), `approvals` table, execution simulated. SC-05 live: turn 1 escalated with no
  approval, turn 2 (Client error 408) answered and cited.
- [x] LLM fallback extended to availability errors (429, 5xx, timeouts; ADR-004) after Gemini 503s in live runs.
  Checkpoint state types registered with the serializer (no msgpack warnings, strict mode passes). 113 offline tests.
- [x] Demo UI (ADR-009, `python -m streamlit run src/app.py`): simulated login with account/tier/sites from the
  data; Chat tab with citations (KB links, policy popovers), action + flags, Diagnostics and nested Steps (from
  traces, with LLM fallback reason); Approvals tab with approve / reject / edit (original and edited payloads kept).
  Site now resolved by rule across turns (ADR-003). SC-01 (2 turns) and an edited SC-03 approval pass via AppTest
  with live LLMs; not yet clicked through in a browser. 121 offline tests.
- [x] Notify the customer in chat when an approval is decided (feat/ui-polish)

**Day 3-5 (Dec 3-5)**
- [x] Scenario evals (ADR-011, PR #11): `eval/scenario_eval.py` replays the 12 scenarios x 3 runs; code checks for
  action, citations, tools, flags, leaks; Groq judge for root cause and must / must-not. SC-04: unverified MFA
  requests are filed as `verified: false` approvals (ADR-010). Baseline: 0/12 scenarios clean.
- [x] Eval fixes (PR #12): Gemini 5xx retried twice before Groq; resolution prompt capped at 20k chars; routing
  (ticket history always, IPsec status for IPsec sites / words, events across sites when no site); verdict
  overrides escalate. Tools 21 -> 33/36, failed LLM calls 8 -> 0.
- [x] Escalation tickets and rules (feat/tickets): `tickets_created` + Tickets tab, queue rule, one ticket per
  conversation (moves up to security / sev1), simulated Sev-1 page; update cadence read from sla_policy.md;
  no duplicate approvals; area carry-over; rule-based findings (disconnects, last-mile alerts, link loss,
  security blocks) and ticket history; repeat contact (2+ same-area tickets in 30 days) forces escalate_human;
  POL-SEC / POL-CRED pinned on security / credential signals; explicit "Root cause:" sentence. 176 offline tests.
  Final eval: 2/12 scenarios clean (SC-05, SC-10); vs baseline: tools 21 -> 33, citations 13 -> 17,
  root cause 31 -> 32, must 5 -> 7, but action 30 -> 26 and must-not 35 -> 32 (SC-12 and SC-02 regressions, see
  eval/scenario_report.md and Known limitations).
- [ ] Fix: finding articles crowd out the question's KB hits under the prompt cap (SC-12)
- [ ] SC-02: ask which site before acting on cross-site events
- [x] Daily ops report (ADR-012, feat/ops-report): `build_ops_report(as_of)` -> reports/ops-<date>.md + "Ops report"
  tab; queue, first-response SLA (on track / at risk / breached from sla_policy.md), escalations with reasons
  from traces, pending approvals with age and unverified label. Agent records stamped with config.NOW.
- [x] answers.md (PR #16): 35 questions through run_turn() as ACC-1011 (healthy, two sites); 34/35 cite a gold
  article; ticket history only for site / account questions; citations deduplicated; manifest contact redacted.
- [x] Conversation memory (ADR-013) + recorded conversations SC-01 / SC-03 / SC-05 with trace export and replay
  (feat/recorded-conversations): chat-turn history, `told` record, short repeat notices, area kept on network
  drift; eval gains no_repeat + responsive. Repetition SC-01 92% -> 15%, SC-03 100% -> 39%.
- [x] Docker (feat/docker): Dockerfile (python:3.12-slim, models baked into /opt/models via MODELS_DIR, non-root,
  healthcheck), docker-compose.yml (app + `cato-var` volume), docker-compose.qdrant.yml (Qdrant server). Verified:
  build 76 s / 1.86 GB, 210 tests in the container, healthy in ~8 s, SC-01 turn, restart keeps state, server Qdrant
  loads 10,687 points. Docker CLI is in ~/.docker/bin (not on the agent shell's PATH by default).
- [x] docs/ARCHITECTURE.md (logical + deployment views, agent contracts, state, partial-failure table, technical
  overview) and docs/RUNBOOK.md (start/stop, data, routine tasks, LLM cost per command, troubleshooting, demo
  checklist); diagrams validated with mermaid-cli. Added the triage-failure test.
- [x] Retrieval failure analysis (eval/retrieval-analysis): stage-by-stage ranks for Q05, Q30 and six conversation
  misses (queries from the final eval's traces, in eval/retrieval_cases.json); found and fixed a pinning bug (POL-CRED
  trimmed when it was already a search hit); conversation-restart test. Proposed fixes not implemented: finding->playbook
  mapping, IPsec encryption-mismatch finding, higher score for finding hits, following policy cross-references.
- [x] UI polish (feat/ui-polish): numbered citation markers linking to the KB section anchor, numbered sources list
  with titles; customer message shown at once; live progress line (run_turn on_step); `.streamlit/config.toml`
  (no first-run email prompt). Approval outcome reaches the conversation (context + one-time chat notice; no-amount
  rule on every pending turn); reviewer hint that approved details are customer-facing.
  Ticket line reworded for customers ("I've passed this to our support team (reference T-…)…"); tickets opened
  by a guardrail flag stay internal.
- [x] Re-recorded SC-01 / SC-03 / SC-05 on the final code (SC-03 approved after turn 2, customer-facing memo).
  Fixed on the way: internal tickets stay hidden in later turns, tool names cited as ids map to their source,
  Client-diagnostics finding, prompt asks for concrete next steps.
- [ ] Later, if time: simulated customer picks the next follow-up by its `if_agent` condition (small LLM
  classifier on Groq, ~1 call per turn), ending the scenario when none applies; keep fixed order as a flag.
- [x] CI (ci/setup, rebased): offline tests on Python 3.12; Docker build + tests in the image + retrieval metrics with
  `--min-recall 0.95`. Token now has `workflow` scope.
- [ ] Docs, diagrams, Docker, optional GitHub Action re-crawl; demo rehearsal

**Before submission**
- [ ] Remove docs/PROJECT_CONTEXT.md from the repo
- [ ] Check that README.md is complete
- [ ] Delete stale branches (local and remote)

**Scope cuts (deliberate, to be documented):** SQLite only (Postgres named as the production path), no AgentCore, simple UI, ops report = Markdown + one more channel, free-tier LLMs only (ADR-004), at most 2 LLM calls per turn (ADR-003).

## Decisions
| # | Decision | Status | Choice |
|---|---|---|---|
| 1 | Agent framework | Decided: ADR-001 | LangGraph with SQLite checkpointer (thread_id = conversation id); interrupt() for HITL |
| 2 | KB crawler | Done: ADR-002 | docs/adr/002-kb-ingestion.md (D1-D8); see "KB snapshot" below. Redirects are recorded as failures, not followed (following one was tried and dropped, see below) |
| 3 | Agent breakdown + orchestration | Decided: ADR-003 | Fixed sequential pipeline guardrail_in → triage → diagnostics → knowledge → resolution → guardrail_out (knowledge uses telemetry findings); approvals run as their own graph so the chat continues |
| 4 | LLM provider + models | Decided: ADR-004 | Gemini Flash-Lite (free tier), Groq gpt-oss-120b fallback on availability errors (429, 5xx, timeouts), behind one llm.call() |
| 5 | Chunking | Decided: ADR-005 | H2/H3 sections (merge < ~50 tokens, split > ~400), `title > section` prefix, slug/section/url metadata; policies too |
| 6 | Retrieval stack (embeddings, BM25, fusion, reranker, threshold) | Decided: ADR-006 | Qdrant (embedded) bge-small dense + BM25 sparse, RRF top 20, MiniLM cross-encoder top 5, refusal threshold tuned on the 35 questions (-3.0); two-stage search: question + one per telemetry finding |
| 7 | Storage (conversations, approvals, traces) | Decided: ADR-007 | One SQLite file: LangGraph checkpointer + `approvals` + `tickets_created` tables. Tickets written in code on escalation; queue security > sev1_oncall > billing > tier2; one per conversation, moved up never down; cadence from sla_policy.md |
| 8 | Observability | Decided: ADR-008 | Own `traces` table in the same SQLite file via one `trace()` helper; LangSmith optional, off by default |
| 9 | UI stack | Decided: ADR-009 | One Streamlit app (Chat + Reviewer pages), both calling the same run_turn() |
| 10 | Guardrails | Decided: ADR-010 | Deterministic: redaction before the graph and in trace(), injection flags + delimited untrusted text, identity from accounts.csv, citation check, approval-gated actions. Flags only in guardrail_in; injection forces escalate_human; approvals filed by guardrail_out via a typed `Resolution.approval`; execution simulated. Unverified MFA requests filed as `verified: false`; verdict overrides escalate (never filed); repeat contact (2+ same-area tickets for the site in 30 days from config.NOW) forces escalate_human |
| 11 | Eval harness | Decided: ADR-011 | Scripted customer replay + rule scoring + Groq LLM judge (12 x 3 runs, report with progress table); recall@5/MRR on own gold labels; no-LLM tests in CI planned (workflow on local ci/setup, not pushed) |
| 12 | Ops report | Decided: ADR-012 | `build_ops_report(as_of=config.NOW)` -> reports/ops-<date>.md + Ops report tab; SLA parsed from sla_policy.md, UTC business hours, at risk at 75% |
| 13 | Conversation memory | Decided: ADR-013 | Earlier turns as chat messages (resolution 6, triage 4) + rule-based `told` record; per-turn rules only for new items |

## Demo-day checklist (personal, not for the submission)
1. Own API keys in `.env` (not the borrowed one).
2. No evals that day: the demo itself uses roughly 30-50 LLM calls on the free tier.
3. Start from a clean `var/cato.sqlite` so Approvals and Tickets show only the demo's items.
4. Start the app 5 minutes early and send one warm-up message (first request loads the index and models).
5. Nothing else using the embedded Qdrant store while the app runs.
6. Fallback if the network or the LLM fails: the recorded conversations and their replay, `answers.md`, the eval
   reports and the ops report all work offline.
7. Docker CLI on this laptop is in `~/.docker/bin` (a terminal opened before installing Docker won't find it).

## Known limitations
- No incident-records tool: claimed incidents (e.g. INC-4471 in SC-03) cannot be verified against Cato records, so
  the "verify the incident reference" rubric item fails; the credit request goes to a human reviewer unverified.
- Retrieval recall: the link-quality playbook (xops-network-playbook-link-quality-sla) is never retrieved for
  SC-02 / SC-06, so its citation fails although the telemetry findings are right.
- No named human owner: the data has no staff roster, so escalations name a queue (e.g. Tier 2 support team),
  not a person; the SC-06 "named human owner" rubric item cannot be met.
- Eval replays follow-ups as a fixed script; `if_agent` conditions are not checked (ADR-011).
- Repeat contact counts same-area tickets only, so it depends on the data's labels (SC-08's earlier `cloud`
  ticket is the same IPsec issue as its `connectivity` turn).
- Retrieval recall also misses the IKEv1-vs-IKEv2 guide (SC-08), the IPsec recommendations article (SC-11) and
  often the BGP neighbor article (SC-01).
- Prompt cap vs findings: each finding's KB article goes first, so the question's own hits can be trimmed
  (SC-12 lost the upgrade playbook and escalated); not fixed.
- No customer region in the data: SLA business hours are counted in UTC.
- No response records in the data: the ops report can only track the first-response clock, so most open data
  tickets show as breached at the reference time.
- Agent tickets and approvals are stamped with config.NOW, so their age at the reference time is always 0.
- Events have no IDs in the data; findings identify security blocks by timestamp, source and destination.

## KB snapshot (decision 2)
- Discovery: https://knowledge.catonetworks.com/llms.txt (the site's machine-readable index, ~1537 English
  links to /docs/<slug>.md). Each .md is raw Markdown with YAML front matter (title, slug, tags,
  updated, published, canonical); index pages have no dates.
- robots.txt: `User-agent: * / Allow: /`, no Crawl-delay. The crawler checks it anyway and uses a 1 req/s delay.
- Crawler: sequential, 3 attempts with backoff, honors Retry-After, does not follow redirects (each URL is
  robots-checked), atomic writes, resumable, host check. The contact for the User-Agent comes from
  KB_CRAWLER_CONTACT in .env.
- Output: kb_snapshot/articles/<slug>.md (raw, unchanged) + manifest.json (crawl times, llms.txt sha256
  a28b5747..., per-article sha256/bytes/title/updated/published/http_status) + failures.jsonl.
- Pinned snapshot: one run, 2026-12-01 09:53-10:24 UTC, 1536/1537 articles. Provenance and known gaps are in
  kb_snapshot/README.md (the reviewer-facing record).
- Known gap: configuring-dts-identity-sso-for-your-account-ea (EA page) -> HTTP 301 -> /docs/configuring-dts-identity-sso-ea.md
  -> HTTP 404. The page looks retired; its GA version configuring-dts-identity-sso is in the snapshot.
- 10 entries have http_status null: they came from the --limit 10 test run and the full crawl resumed from them.
- Redirect handling, tried and dropped (2026-12-01): following one safe redirect (D9) + manifest carry-forward on
  resume (D10) were built and tested, but the only redirect on the site ends in a 404, so they added ~200 lines for
  no gain. The resume run also picked up a newer llms.txt (1538 links), mixing two site versions in one snapshot.
  Reverted the code and restored the single-run snapshot. Revisit only if incremental re-crawl is done (bonus).
- Notes for chunking: every article starts with the same "Documentation Index" blockquote (strip it);
  internal links are relative (/v1/docs/...); images use long signed CDN URLs (drop them).
- Raw snapshot and processing stay separate: changing chunking never requires a re-crawl.

## Runbook notes / lessons learned
- Long runs: `caffeinate -i nohup .venv/bin/python -u -m <module> > logs/x.log 2>&1 &`.
  Without `-u`, Python buffers output and the log looks empty. Check progress with `ls kb_snapshot/articles | wc -l`.
- Use `.venv/bin/python -m pip` until the venv is recreated.
- Open ~/PycharmProjects/CatoSupportAgent itself in PyCharm, not the old PythonProject wrapper; Claude Code starts in the open project's folder.
- A privacy hook blocks writing personal data (like an email) into code, so personal values go in .env.

## Q&A log (worth remembering for the interview)
- **Why do the tools take customer_id?** Tenant scoping in the tool layer: even a fooled LLM can't read another
  customer's site, because the tool won't return it. The error is the same as for a site that doesn't exist.
- **Why are some tool fields untyped?** The status/client files differ per scenario. Shared fields are typed;
  scenario-specific evidence (e.g. static_ranges_overriding, psk_last_changed) passes through instead of being dropped.
- **How were llms.txt and robots.txt found?** robots.txt is a fixed, standard location (/robots.txt) on every
  site, and checking it is the first step of any polite crawl. llms.txt is a newer convention: a Markdown
  index that a site publishes at /llms.txt so LLM tools can find its content. It turned up as a top search
  result for the KB domain, and every KB article also points to it. Fetching one article URL with .md
  appended showed the site serves clean Markdown, so no HTML parsing was needed. Claude Code then
  verified both files live before planning.
