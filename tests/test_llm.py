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


def test_rate_limit_falls_back_to_groq(fake_providers):
    fake_providers["primary"] = _fail(ModelRateLimitError("429"))
    out = llm.get_llm(Answer).invoke([("human", "hi")])
    assert out["parsed"].text == "groq" and fake_providers["calls"] == ["gemini", "groq"]


@pytest.mark.parametrize("exc", [
    GoogleAPIError(code=503, response_json={"error": {"message": "high demand", "status": "UNAVAILABLE"}}),
    httpx.ReadTimeout("timed out"),
])
def test_unavailable_gemini_falls_back_to_groq(fake_providers, exc):
    fake_providers["primary"] = _fail(exc)
    out = llm.get_llm(Answer).invoke([("human", "hi")])
    assert out["parsed"].text == "groq" and fake_providers["calls"] == ["gemini", "groq"]


def test_other_errors_do_not_fall_back(fake_providers):
    fake_providers["primary"] = _fail(ModelAuthenticationError("bad key"))
    with pytest.raises(ModelAuthenticationError):
        llm.get_llm(Answer).invoke([("human", "hi")])
    assert fake_providers["calls"] == ["gemini"]


def test_call_writes_llm_trace_row(fake_providers, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "t.sqlite")
    assert llm.call(Answer, "sys", "user", conversation_id="c1", turn=2, step="triage").text == "gemini"
    conn = storage.connect()
    try:
        row = conn.execute("SELECT conversation_id, turn, step, kind, output, error, tokens FROM traces").fetchone()
    finally:
        conn.close()
    assert row[:4] == ("c1", 2, "triage", "llm") and row[5] is None and row[6] == 7
    assert json.loads(row[4]) == {"model": "fake", "parsed": {"text": "gemini"}}
