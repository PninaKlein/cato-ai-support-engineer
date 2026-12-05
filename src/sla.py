"""Update commitments read from data/sla_policy.md ("Update cadence"), so the policy file stays the source."""

import functools
import re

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
