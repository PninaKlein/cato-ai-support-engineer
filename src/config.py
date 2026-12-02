"""Project constants: the frozen clock, data and database paths, tool limits."""

from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

NOW = datetime(2026, 8, 28, 17, 0, tzinfo=timezone.utc)  # frozen telemetry time

DATA_DIR = ROOT / "data"
ACCOUNTS_CSV = DATA_DIR / "tickets" / "accounts.csv"
TICKETS_JSONL = DATA_DIR / "tickets" / "tickets.jsonl"
TELEMETRY_DIR = DATA_DIR / "telemetry"

DB_PATH = ROOT / "var" / "cato.sqlite"

TOOL_TIMEOUT_S = 5.0
MAX_EVENTS = 50
