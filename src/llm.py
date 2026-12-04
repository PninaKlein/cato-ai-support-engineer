"""LLM access (ADR-004): Gemini Flash-Lite, Groq gpt-oss-120b when Gemini is unavailable, structured output."""

import functools
import time

import httpx
from langchain_core.exceptions import ModelAPIError, ModelRateLimitError, ModelTimeoutError
from pydantic import BaseModel

from src import config, storage

# Availability errors switch provider: rate limits, 5xx (e.g. 503 overloaded) and timeouts.
# Other errors (bad key, bad request) surface as they are.
FALLBACK_ERRORS = (ModelRateLimitError, ModelAPIError, ModelTimeoutError, httpx.TimeoutException)


@functools.cache
def _models():
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_groq import ChatGroq

    gemini = ChatGoogleGenerativeAI(  # no temperature: Gemini 3.x ignores it and warns
        model=config.GEMINI_MODEL,
        timeout=config.LLM_TIMEOUT_S, max_retries=1,  # 1 = no retries (SDK quirk), fall back at once
    )
    groq = ChatGroq(
        model=config.GROQ_MODEL, temperature=config.LLM_TEMPERATURE,
        timeout=config.LLM_TIMEOUT_S, max_retries=1,
    )
    return gemini, groq


def _structured(model, schema: type[BaseModel]):
    return model.with_structured_output(schema, include_raw=True)


def get_llm(schema: type[BaseModel]):
    """Runnable returning {"raw", "parsed", "parsing_error"} for `schema`."""
    gemini, groq = _models()
    return _structured(gemini, schema).with_fallbacks(
        [_structured(groq, schema)], exceptions_to_handle=FALLBACK_ERRORS
    )


def call(schema: type[BaseModel], system: str, user: str, *, conversation_id: str, turn: int, step: str):
    """One structured LLM call with one `llm` trace row. Raises if it fails or doesn't parse."""
    start = time.monotonic()
    out, error = None, None
    try:
        out = get_llm(schema).invoke([("system", system), ("human", user)])
        if out["parsed"] is None:
            raise ValueError(f"unparseable LLM output: {out['parsing_error']}")
        return out["parsed"]
    except Exception as e:
        error = f"{type(e).__name__}: {str(e).splitlines()[0] if str(e) else ''}"
        raise
    finally:
        raw = (out or {}).get("raw")
        storage.trace(
            conversation_id, turn, step, "llm",
            input={"system": system, "user": user},
            output={
                "model": getattr(raw, "response_metadata", {}).get("model_name"),
                "parsed": out["parsed"].model_dump(mode="json") if out and out["parsed"] else None,
            },
            error=error,
            latency_ms=round((time.monotonic() - start) * 1000),
            tokens=(getattr(raw, "usage_metadata", None) or {}).get("total_tokens"),
        )
