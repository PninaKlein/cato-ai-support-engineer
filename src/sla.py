"""SLA rules read from data/sla_policy.md, so the policy file stays the source: update cadence, first-response
targets, business hours."""

import functools
import re
from dataclasses import dataclass
from datetime import datetime, timedelta

from src import config

_LINE = re.compile(r"^- (P[1-4](?:/P[1-4])*): (.+?)\.?$")


@functools.cache
def update_cadence() -> dict[str, str]:
    """{"P1": "every 30 minutes until mitigated", "P2": "every 4 business hours", ...}"""
    text = config.SLA_POLICY.read_text(encoding="utf-8")
    section = text.split("## Update cadence", 1)[1].split("\n## ", 1)[0]
    out = {}
    for line in section.splitlines():
        if m := _LINE.match(line.strip()):
            cadence = re.sub(r"\s*\(see [^)]*\)", "", m.group(2)).removeprefix("customer update ").strip()
            out |= {p: cadence for p in m.group(1).split("/")}
    missing = {"P1", "P2", "P3", "P4"} - out.keys()
    if missing:
        raise ValueError(f"sla_policy.md: no update cadence for {', '.join(sorted(missing))}")
    return out


# --- first-response targets and business hours (ops report, ADR-012) ---

@dataclass(frozen=True)
class Target:
    minutes: int
    business: bool  # counts only business hours; P1 runs 24x7


@dataclass(frozen=True)
class Policy:
    first_response: dict[str, dict[str, Target]]  # priority -> tier -> target
    hours: tuple[int, int]  # business hours (start, end), Mon-Fri, UTC (the data has no customer region)
    exceptions: list[tuple[str, str, int]]  # (product area, tier, business minutes): a cap whatever the priority


def _minutes(cell: str, day_minutes: int) -> int:
    m = re.match(r"(\d+)\s*(min|hours?|business hours?|business days?)", cell.strip())
    if not m:
        raise ValueError(f"sla_policy.md: cannot read duration {cell!r}")
    n, unit = int(m.group(1)), m.group(2)
    return n * (1 if unit == "min" else day_minutes if "day" in unit else 60)


@functools.cache
def policy() -> Policy:
    text = config.SLA_POLICY.read_text(encoding="utf-8")
    hm = re.search(r"Mon-Fri (\d\d):\d\d-(\d\d):\d\d", text)
    if not hm:
        raise ValueError("sla_policy.md: no business hours (Mon-Fri HH:MM-HH:MM)")
    hours = (int(hm.group(1)), int(hm.group(2)))
    day = (hours[1] - hours[0]) * 60
    first = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and re.fullmatch(r"P[1-4]", cells[0]):
            first[cells[0]] = {tier: Target(_minutes(cell, day), "24x7" not in cell)
                               for tier, cell in (("Premium", cells[2]), ("Standard", cells[3]))}
    if set(first) != {"P1", "P2", "P3", "P4"}:
        raise ValueError(f"sla_policy.md: response targets found for {sorted(first)}")
    exceptions = [(a, t, int(n) * 60) for a, t, n in re.findall(
        r"product area `(\w+)`\) on (\w+) accounts must receive a substantive response within (\d+) business hours",
        text.replace("\n", " "))]
    return Policy(first, hours, exceptions)


def first_response_target(priority: str, tier: str, area: str | None = None) -> Target:
    p = policy()
    target = p.first_response[priority][tier]
    for ex_area, ex_tier, minutes in p.exceptions:
        if area == ex_area and tier == ex_tier and target.business and minutes < target.minutes:
            target = Target(minutes, True)
    return target


def _windows(start: datetime, end: datetime):
    """Business-hour windows (UTC) overlapping [start, end)."""
    open_h, close_h = policy().hours
    day = start.replace(hour=0, minute=0, second=0, microsecond=0)
    while day < end:
        if day.weekday() < 5:
            lo, hi = max(start, day + timedelta(hours=open_h)), min(end, day + timedelta(hours=close_h))
            if lo < hi:
                yield lo, hi
        day += timedelta(days=1)


def elapsed_minutes(start: datetime, end: datetime, business: bool) -> float:
    if end <= start:
        return 0.0
    if not business:
        return (end - start).total_seconds() / 60
    return sum((hi - lo).total_seconds() / 60 for lo, hi in _windows(start, end))


def due_at(start: datetime, target: Target) -> datetime:
    if not target.business:
        return start + timedelta(minutes=target.minutes)
    left = target.minutes
    for lo, hi in _windows(start, start + timedelta(days=60)):
        span = (hi - lo).total_seconds() / 60
        if left <= span:
            return lo + timedelta(minutes=left)
        left -= span
    raise ValueError("target does not fit in 60 days of business hours")
