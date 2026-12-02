# Architecture decision records

One decision per ADR, half a page max (template: `000-template.md`).

| ADR | Decision | Status |
|---|---|---|
| [001](001-agent-framework.md) | Agent framework: LangGraph with SQLite checkpointer | Accepted |
| [002](002-kb-ingestion.md) | KB ingestion: llms.txt crawler and pinned snapshot | Accepted |
| [003](003-agents-and-orchestration.md) | Agents and orchestration: fixed 6-agent pipeline, approvals as their own graph | Accepted |
| [004](004-llm-provider.md) | LLM provider: Gemini Flash-Lite, Groq gpt-oss-120b fallback | Accepted |
| [005](005-chunking.md) | Chunking: heading-aware sections with title > section prefix | Accepted |
| [006](006-retrieval.md) | Retrieval: Qdrant hybrid (bge-small + BM25, RRF), cross-encoder rerank, refusal threshold | Accepted |
| [007](007-storage.md) | Storage: one SQLite file (checkpointer, approvals, created tickets) | Accepted |
| [008](008-observability.md) | Observability: own traces table, optional LangSmith | Accepted |
| [009](009-ui.md) | UI: one Streamlit app, Chat and Reviewer pages, shared `run_turn()` | Accepted |
| [010](010-guardrails.md) | Guardrails: deterministic redaction, injection checks, data-based identity, citation check, hard limits | Accepted |
| [011](011-evals.md) | Evals: scripted customer, rule scoring + LLM judge, retrieval metrics, CI | Accepted |
| [012](012-ops-report.md) | Ops report: Markdown file + Reviewer page | Accepted |
