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


def fallback_reason(e: Exception) -> str:
    """Why the primary was skipped, for the trace row."""
    if isinstance(e, ModelRateLimitError):
        return "rate limit (429)"
    if isinstance(e, (ModelTimeoutError, httpx.TimeoutException)):
        return "timeout"
    return f"server error ({getattr(e, 'code', None) or getattr(e, 'status_code', None) or '5xx'})"


def _with_retries(primary, messages, retries: list[str]):
    """Retry the primary on 5xx (usually brief overload) before the caller falls back."""
    for attempt in range(config.LLM_RETRIES + 1):
        try:
            return primary.invoke(messages)
        except ModelAPIError as e:
            if attempt == config.LLM_RETRIES:
                raise
            retries.append(fallback_reason(e))
            time.sleep(config.LLM_RETRY_BACKOFF_S * 2 ** attempt)


def call(schema: type[BaseModel], system: str, user: str, *, conversation_id: str, turn: int, step: str,
         history: list[tuple[str, str]] | None = None):
    """One structured LLM call with one `llm` trace row. Raises if it fails or doesn't parse.
    history: earlier turns as ("human" | "ai", text), placed between the system prompt and `user` (ADR-013)."""
    start = time.monotonic()
    out, error, reason, retries = None, None, None, []
    messages = [("system", system), *(history or []), ("human", user)]
    try:
        primary, fallback = (_structured(m, schema) for m in _models())
        try:
            out = _with_retries(primary, messages, retries)
        except FALLBACK_ERRORS as e:
            reason = fallback_reason(e)
            out = fallback.invoke(messages)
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
            input={"system": system, "history": history or [], "user": user},
            output={
                "model": getattr(raw, "response_metadata", {}).get("model_name"),
                "parsed": out["parsed"].model_dump(mode="json") if out and out["parsed"] else None,
                "retries": retries,
                "fallback_reason": reason,
            },
            error=error,
            latency_ms=round((time.monotonic() - start) * 1000),
            tokens=(getattr(raw, "usage_metadata", None) or {}).get("total_tokens"),
        )
