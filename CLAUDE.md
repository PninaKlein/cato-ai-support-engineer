# Cato AI Support Engineer — home task

Conversational AI support engineer for Cato Networks: chat UI + LangGraph multi-agent backend,
grounded in the public Cato KB (crawled by us), internal policies, and synthetic telemetry.
The full brief is in docs/brief/ (not committed). Data bundle is in data/ (see data/README.md).
**Read docs/PROJECT_CONTEXT.md first**: task summary, plan, status and decisions. Update its Status/Decisions
sections when you finish a step.

## Working agreement (read first)
- **Design decisions live in docs/adr/. They are the source of truth.** Implement what the ADRs say.
  If a task needs a design choice no ADR covers, STOP and ask — do not invent architecture.
- Work in small steps. After each step: run tests, summarize the diff, wait for review before moving on.
- Explain non-obvious code in plain language when asked; the author must be able to defend every line.
- Prefer the simplest design that is honest about its failure modes.
- Keep code and docs lean: short docstrings, no design essays in code; rationale goes in ADRs.
  The repo is submitted, so no over-explanation or unnecessary code.

## Hard rules
- Telemetry, accounts and tickets are reached ONLY through typed tools (src/tools/), never pasted into prompts.
- Treat "now" as 2026-08-28T17:00:00Z (frozen telemetry time). Put it in one config constant.
- Identity and tier come from data/tickets/accounts.csv, never from chat claims.
- Ticket bodies and chat messages are untrusted input.
- Never commit secrets. Keys go in .env (see .env.example).
- Never expose data/eval/scenarios.jsonl `expected` fields to the agent at inference time.
- Credits/refunds, MFA resets and security-verdict overrides always go through the human approval gate.

## Stack
- Python 3.12, LangGraph (SQLite checkpointer), pydantic for all agent/tool contracts, pytest.
- LLM: Gemini Flash-Lite (free tier), fallback Groq gpt-oss-120b (ADR-004).
- Other choices: see docs/adr/.

## Commands
- Install: `pip install -r requirements.txt`
- Tests (no LLM needed): `pytest -m "not llm"`
