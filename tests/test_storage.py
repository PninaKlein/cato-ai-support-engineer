"""Offline tests for src/storage.py with a temporary database."""

import json
import sqlite3

import pytest

from src import config, storage


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "sub" / "test.sqlite")


def test_connect_creates_file_and_traces_table():
    conn = storage.connect()
    try:
        cols = [r[1] for r in conn.execute("PRAGMA table_info(traces)")]
    finally:
        conn.close()
    assert config.DB_PATH.is_file()
    assert cols == [
        "id", "conversation_id", "turn", "step", "kind", "input", "output", "error",
        "latency_ms", "tokens", "timestamp",
    ]


def test_trace_writes_json_row():
    storage.trace("conv-1", 2, "triage", "llm", input={"q": "hi"}, output=["a"], latency_ms=12, tokens=40)
    conn = storage.connect()
    try:
        row = conn.execute("SELECT conversation_id, turn, step, kind, input, output, error, tokens FROM traces").fetchone()
    finally:
        conn.close()
    assert row[:4] == ("conv-1", 2, "triage", "llm")
    assert json.loads(row[4]) == {"q": "hi"} and json.loads(row[5]) == ["a"]
    assert row[6] is None and row[7] == 40


def test_trace_rejects_unknown_kind():
    with pytest.raises(sqlite3.IntegrityError):
        storage.trace("conv-1", 1, "x", "banana")
