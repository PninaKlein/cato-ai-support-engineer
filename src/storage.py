"""SQLite storage (ADR-007): one file, with the traces (ADR-008), approvals and tickets_created tables."""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from src import config
from src.guardrails import redact_obj

_TRACES = """
CREATE TABLE IF NOT EXISTS traces (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT NOT NULL,
    turn INTEGER NOT NULL,
    step TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('agent', 'tool', 'retrieval', 'llm', 'reply')),
    input TEXT,
    output TEXT,
    error TEXT,
    latency_ms INTEGER,
    tokens INTEGER,
    timestamp TEXT NOT NULL
)"""

_APPROVALS = """
CREATE TABLE IF NOT EXISTS approvals (
    id TEXT PRIMARY KEY,
    conversation_id TEXT NOT NULL,
    turn INTEGER NOT NULL,
    action TEXT NOT NULL CHECK (action IN ('credit', 'mfa_reset', 'verdict_override')),
    payload TEXT NOT NULL,
    edited_payload TEXT,
    status TEXT NOT NULL CHECK (status IN ('pending', 'approved', 'edited', 'rejected')),
    reviewer TEXT,
    note TEXT,
    created_at TEXT NOT NULL,
    decided_at TEXT,
    executed_at TEXT
)"""


_TICKETS = """
CREATE TABLE IF NOT EXISTS tickets_created (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id TEXT,
    site_id TEXT,
    conversation_id TEXT NOT NULL,
    queue TEXT NOT NULL CHECK (queue IN ('security', 'sev1_oncall', 'billing', 'tier2_support')),
    severity TEXT NOT NULL,
    summary TEXT NOT NULL,
    evidence TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'closed')),
    created_at TEXT NOT NULL
)"""


def now() -> str:
    """Wall clock, for traces (latency and order are real)."""
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def data_now() -> str:
    """The data's frozen time (config.NOW), for business records: tickets and approvals (ADR-012)."""
    return config.NOW.isoformat(timespec="milliseconds")


def connect(path: Path | None = None) -> sqlite3.Connection:
    """Open the database (default config.DB_PATH), creating the file and tables if needed."""
    path = Path(path or config.DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute(_TRACES)
    conn.execute(_APPROVALS)
    conn.execute(_TICKETS)
    if "edited_payload" not in [r[1] for r in conn.execute("PRAGMA table_info(approvals)")]:  # older dev databases
        conn.execute("ALTER TABLE approvals ADD COLUMN edited_payload TEXT")
    return conn


def _json(value) -> str | None:
    return None if value is None else json.dumps(value, default=str, ensure_ascii=False)


def trace(
    conversation_id: str,
    turn: int,
    step: str,
    kind: str,
    input=None,
    output=None,
    error=None,
    latency_ms: int | None = None,
    tokens: int | None = None,
) -> None:
    """Write one trace row. input/output/error are redacted (ADR-010) and stored as JSON."""
    input, output, error = redact_obj(input), redact_obj(output), redact_obj(error)
    row = (
        conversation_id, turn, step, kind, _json(input), _json(output), _json(error),
        latency_ms, tokens, now(),
    )
    conn = connect()
    try:
        with conn:
            conn.execute(
                "INSERT INTO traces (conversation_id, turn, step, kind, input, output, error,"
                " latency_ms, tokens, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                row,
            )
    finally:
        conn.close()
