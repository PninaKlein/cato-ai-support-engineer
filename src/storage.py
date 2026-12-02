"""SQLite storage (ADR-007): one file, with the traces table from ADR-008."""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from src import config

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


def connect(path: Path | None = None) -> sqlite3.Connection:
    """Open the database (default config.DB_PATH), creating the file and tables if needed."""
    path = Path(path or config.DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute(_TRACES)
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
    """Write one trace row. input/output/error are stored as JSON."""
    # TODO(ADR-010): redact here
    row = (
        conversation_id, turn, step, kind, _json(input), _json(output), _json(error),
        latency_ms, tokens, datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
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
