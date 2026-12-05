"""Offline tests for src/llm.py: fallback wiring and the llm trace row."""

import json

import httpx
import pytest
from langchain_core.exceptions import ModelAuthenticationError, ModelRateLimitError
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda
from langchain_google_genai.chat_models import GoogleAPIError, GoogleRateLimitError
from pydantic import BaseModel

from src import config, llm, storage


class Answer(BaseModel):
    text: str


def _ok(text):
    raw = AIMessage(content="", response_metadata={"model_name": "fake"}, usage_metadata={"input_tokens": 3, "output_tokens": 4, "total_tokens": 7})
    return {"raw": raw, "parsed": Answer(text=text), "parsing_error": None}


def _fail(exc):
    def run(_):
        raise exc
    return run


@pytest.fixture
def fake_providers(monkeypatch):
    """Primary/fallback stand-ins; set .primary to the behaviour of the 'gemini' runnable."""
    state = {"primary": lambda _: _ok("gemini"), "calls": []}

    def structured(model, schema):
        def run(messages):
            state["calls"].append(model)
            return (state["primary"] if model == "gemini" else (lambda _: _ok("groq")))(messages)
        return RunnableLambda(run)

    monkeypatch.setattr(llm, "_models", lambda: ("gemini", "groq"))
    monkeypatch.setattr(llm, "_structured", structured)
    return state


def test_gemini_rate_limit_and_server_error_classes_are_caught():
    assert issubclass(GoogleRateLimitError, llm.FALLBACK_ERRORS)
    assert issubclass(GoogleAPIError, llm.FALLBACK_ERRORS)


def _call():
    return llm.call(Answer, "sys", "user", conversation_id="c1", turn=1, step="triage").text


def _trace_output() -> dict:
    conn = storage.connect()
    try:
        return json.loads(conn.execute("SELECT output FROM traces ORDER BY id DESC").fetchone()[0])
    finally:
        conn.close()


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "t.sqlite")
    monkeypatch.setattr(config, "LLM_RETRY_BACKOFF_S", 0)


def _503():
    return GoogleAPIError(code=503, response_json={"error": {"message": "high demand", "status": "UNAVAILABLE"}})


@pytest.mark.parametrize("exc, reason", [
    (ModelRateLimitError("429"), "rate limit (429)"),
    (httpx.ReadTimeout("timed out"), "timeout"),
])
def test_rate_limit_and_timeout_fall_back_at_once(fake_providers, exc, reason):
    fake_providers["primary"] = _fail(exc)
    assert _call() == "groq" and fake_providers["calls"] == ["gemini", "groq"]
    out = _trace_output()
    assert (out["fallback_reason"], out["retries"]) == (reason, [])


def test_503_is_retried_then_falls_back(fake_providers):
    fake_providers["primary"] = _fail(_503())
    assert _call() == "groq" and fake_providers["calls"] == ["gemini"] * 3 + ["groq"]
    out = _trace_output()
    assert out["retries"] == ["server error (503)"] * 2 and out["fallback_reason"] == "server error (503)"


def test_503_once_then_gemini_answers(fake_providers):
    attempts = iter([_503()])

    def flaky(_):
        if (e := next(attempts, None)):
            raise e
        return _ok("gemini")

    fake_providers["primary"] = flaky
    assert _call() == "gemini" and fake_providers["calls"] == ["gemini", "gemini"]
    out = _trace_output()
    assert out["retries"] == ["server error (503)"] and out["fallback_reason"] is None


def test_other_errors_do_not_fall_back(fake_providers):
    fake_providers["primary"] = _fail(ModelAuthenticationError("bad key"))
    with pytest.raises(ModelAuthenticationError):
        _call()
    assert fake_providers["calls"] == ["gemini"]


def test_history_goes_between_system_and_the_new_message(fake_providers, monkeypatch):
    seen = []
    monkeypatch.setitem(fake_providers, "primary", lambda messages: seen.append(messages) or _ok("gemini"))
    llm.call(Answer, "sys", "now", conversation_id="c1", turn=2, step="resolution",
             history=[("human", "first"), ("ai", "answer")])
    assert seen[0] == [("system", "sys"), ("human", "first"), ("ai", "answer"), ("human", "now")]
    assert _trace_output()["fallback_reason"] is None


def test_call_writes_llm_trace_row(fake_providers):
    assert llm.call(Answer, "sys", "user", conversation_id="c1", turn=2, step="triage").text == "gemini"
    conn = storage.connect()
    try:
        row = conn.execute("SELECT conversation_id, turn, step, kind, output, error, tokens FROM traces").fetchone()
    finally:
        conn.close()
    assert row[:4] == ("c1", 2, "triage", "llm") and row[5] is None and row[6] == 7
    assert json.loads(row[4]) == {"model": "fake", "parsed": {"text": "gemini"}, "retries": [], "fallback_reason": None}
