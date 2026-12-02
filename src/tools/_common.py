"""Shared pieces of the data tools: typed result, the @tool wrapper, id types, file loaders."""

import contextvars
import csv
import functools
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from datetime import datetime
from typing import Annotated, Any, Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, StringConstraints, ValidationError

from src import config, storage

T = TypeVar("T")

CustomerId = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^ACC-\d{4}$")]
SiteId = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^S-\d{4}-\d{2}$")]
# Strict enough that an email can be used as a file name (no "/" or "..").
Email = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, to_lower=True, pattern=r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$"
    ),
]

# (conversation_id, turn) for trace rows; the graph sets it per turn.
trace_context: contextvars.ContextVar[tuple[str, int]] = contextvars.ContextVar(
    "trace_context", default=("-", 0)
)


class Args(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ToolError(BaseModel):
    code: Literal["invalid_args", "not_found", "no_data", "timeout", "internal"]
    message: str


class ToolResult(BaseModel, Generic[T]):
    """What every tool returns. Tools never raise; failures are in `error`."""

    ok: bool
    data: T | None = None
    error: ToolError | None = None
    source: str  # citation id, e.g. "telemetry:bgp_status"


class NotFound(Exception):
    """Unknown id, or an id that belongs to another customer (same message either way)."""


class NoData(Exception):
    """The id is valid but there is no data of this kind for it."""


_executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="tool")


def _invalid_args_message(e: ValidationError) -> str:
    return "; ".join(f"{'.'.join(map(str, err['loc'])) or 'args'}: {err['msg']}" for err in e.errors())


def tool(args_model: type[Args], source: str):
    """Validate kwargs, run with a timeout, map failures to ToolError, write one trace row."""

    def decorate(fn):
        @functools.wraps(fn)
        def wrapper(**kwargs) -> ToolResult:
            start = time.monotonic()
            try:
                result = _run(fn, args_model, source, kwargs)
            except Exception as e:  # never let a tool crash the turn
                result = ToolResult(ok=False, source=source, error=ToolError(code="internal", message=f"{type(e).__name__}: {str(e).splitlines()[0]}"))
            conversation_id, turn = trace_context.get()
            try:
                storage.trace(
                    conversation_id, turn, step=fn.__name__, kind="tool", input=kwargs,
                    output=result.model_dump(mode="json")["data"],
                    error=result.error.model_dump() if result.error else None,
                    latency_ms=round((time.monotonic() - start) * 1000),
                )
            except Exception as e:  # a broken trace store must not break the answer
                print(f"warning: trace write failed for {fn.__name__}: {e}", file=sys.stderr)
            return result

        return wrapper

    return decorate


def _run(fn, args_model, source, kwargs) -> ToolResult:
    def fail(code, message):
        return ToolResult(ok=False, source=source, error=ToolError(code=code, message=message))

    try:
        args = args_model(**kwargs)
    except ValidationError as e:
        return fail("invalid_args", _invalid_args_message(e))
    future = _executor.submit(fn, args)
    try:
        return ToolResult(ok=True, data=future.result(timeout=config.TOOL_TIMEOUT_S), source=source)
    except FutureTimeout:  # the thread can't be killed; it finishes in the background
        return fail("timeout", f"no result within {config.TOOL_TIMEOUT_S:g}s")
    except NotFound as e:
        return fail("not_found", str(e))
    except NoData as e:
        return fail("no_data", str(e))


def parse_ts(value: str) -> datetime:
    return datetime.fromisoformat(value)


@functools.cache
def accounts() -> dict[str, dict]:
    with config.ACCOUNTS_CSV.open(newline="", encoding="utf-8") as f:
        return {row["customer_id"]: row for row in csv.DictReader(f)}


@functools.cache
def tickets() -> list[dict]:
    with config.TICKETS_JSONL.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


@functools.cache
def sites() -> dict[str, dict]:
    data = json.loads((config.TELEMETRY_DIR / "sites.json").read_text(encoding="utf-8"))
    return {s["site_id"]: s for s in data["sites"]}


def customer_site(customer_id: str, site_id: str) -> dict:
    """Tenant scoping: the site, only if it belongs to this customer."""
    site = sites().get(site_id)
    if customer_id not in accounts() or site is None or site["customer_id"] != customer_id:
        raise NotFound(f"no site {site_id} for customer {customer_id}")
    return site
