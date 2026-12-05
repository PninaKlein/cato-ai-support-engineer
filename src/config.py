"""Project constants: the frozen clock, data and database paths, tool limits, models."""

import os
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

NOW = datetime(2026, 8, 28, 17, 0, tzinfo=timezone.utc)  # frozen telemetry time

DATA_DIR = ROOT / "data"
ACCOUNTS_CSV = DATA_DIR / "tickets" / "accounts.csv"
TICKETS_JSONL = DATA_DIR / "tickets" / "tickets.jsonl"
SLA_POLICY = DATA_DIR / "sla_policy.md"
TELEMETRY_DIR = DATA_DIR / "telemetry"

DB_PATH = ROOT / "var" / "cato.sqlite"

TOOL_TIMEOUT_S = 5.0
MAX_EVENTS = 50

GEMINI_MODEL = "gemini-3.5-flash-lite"  # ADR-004 primary
GROQ_MODEL = "openai/gpt-oss-120b"  # ADR-004 fallback on 429, 5xx (after retries) and timeouts
LLM_TEMPERATURE = 0.0
LLM_TIMEOUT_S = 30.0
LLM_RETRIES = 2  # Gemini 5xx (e.g. 503 overloaded) retries before falling back to Groq
LLM_RETRY_BACKOFF_S = 2.0  # waits 2 s, then 4 s
RESOLUTION_MAX_CHARS = 20_000  # resolution prompt cap: Groq's free tier rejects ~25k+ chars (413)
CONTEXT_EVENTS = 15  # newest events per get_events call sent to resolution
CONTEXT_MESSAGE_CHARS = 1500  # earlier messages are cut to this length in the resolution prompt
HISTORY_TURNS_RESOLUTION = 6  # earlier messages sent to resolution as chat turns (ADR-013)
HISTORY_TURNS_TRIAGE = 4  # earlier messages shown to triage, each cut to 300 chars

DIAG_EVENTS_WINDOW_H = 168  # how far back diagnostics reads events
REPEAT_CONTACT_DAYS = 30  # earlier tickets for the same site within this window...
REPEAT_CONTACT_TICKETS = 2  # ...at or above this count force escalate_human (third contact)

# Daily ops report (ADR-012)
REPORTS_DIR = ROOT / "reports"
SLA_AT_RISK = 0.75  # share of the first-response target elapsed that counts as "at risk"
ESCALATION_WINDOW_H = 24  # escalations listed in the report: this many hours before as_of

# Retrieval (ADR-005, ADR-006). Models run via fastembed (ONNX), cached in var/models.
KB_SNAPSHOT_DIR = ROOT / "kb_snapshot"
INDEX_DIR = ROOT / "index"
MODELS_DIR = Path(os.getenv("MODELS_DIR", ROOT / "var" / "models"))  # the Docker image bakes them into /opt/models
QDRANT_PATH = ROOT / "var" / "qdrant"
QDRANT_URL = os.getenv("QDRANT_URL")  # set to use a Qdrant server instead of embedded mode
EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5")
SPARSE_MODEL = "Qdrant/bm25"
RERANK_MODEL = os.getenv("RERANK_MODEL", "Xenova/ms-marco-MiniLM-L-6-v2")
PREFETCH_K = 20  # dense and BM25 candidates each, before fusion
RRF_K = 60
KB_ARTICLE_TOKENS = 1200  # cap when a hit is expanded to its article
KB_CONTEXT_TOKENS = 4000  # cap on KB text sent to resolution
RETRIEVAL_THRESHOLD = -3.0  # best rerank score below this: KB does not cover it (eval/retrieval_report.md)
