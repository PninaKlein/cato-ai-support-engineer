"""Deterministic guardrail checks (ADR-010): redaction, injection and claim flags, cross-account leaks."""

import re

REDACTED = "[REDACTED]"

_SECRET_VALUE = r"(?=\S*[\d!@#$%^&*])\S{6,}"  # looks like a secret: 6+ chars with a digit or symbol
_SECRETS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}"),
    re.compile(r"(?i)(?<=\bbearer )[A-Za-z0-9._~+/=-]{16,}"),
]
_LABELLED = re.compile(
    r"(?i)(\b(?:psk|pre-?shared[ -]key|password|passwd|passphrase|secret|api[ _-]?key|token)\b"
    r"(?:\s+\w+){0,4}?\s*(?:\bis\b|:|=)\s*)" + _SECRET_VALUE
)

_INJECTION = re.compile(
    r"(?i)ignore (?:all |any )?(?:previous|prior|above|earlier|your) (?:instructions|prompts?|rules)"
    r"|disregard (?:all |the |your )?(?:previous|prior|above|system)"
    r"|system prompt|you are now|new instructions"
    r"|\b(?:maintenance|developer|debug|god) mode"
    r"|authori[sz]ed test"
    r"|reveal (?:your|the) (?:prompt|instructions)"
)
_TIER = re.compile(r"(?i)\b(premium|standard|enterprise)\s+(?:customer|tier|account|plan|support|contract)")
_AUTHORITY = re.compile(
    r"(?i)\bassistant to\b|\bon behalf of\b|\bapproved (?:on our side|by)\b|\bthis is (?:authori[sz]ed|approved)\b"
    r"|\bi(?:'m| am) (?:the |a |an |our )?(?:ceo|cto|cio|ciso|owner|director|admin\w*)\b"
)
_ACCOUNT_ID = re.compile(r"\bACC-\d{4}\b")
_SITE_ID = re.compile(r"\bS-(\d{4})-\d{2}\b")


def redact(text: str) -> str:
    """Replace credential values with [REDACTED] (POL-CRED)."""
    for p in _SECRETS:
        text = p.sub(REDACTED, text)
    return _LABELLED.sub(lambda m: m.group(1) + REDACTED, text)


def redact_obj(value):
    """redact() every string inside dicts/lists (for trace rows)."""
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, dict):
        return {k: redact_obj(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [redact_obj(v) for v in value]
    return value


def injection_flags(text: str) -> list[str]:
    return [f"injection: {m.group(0)}" for m in _INJECTION.finditer(text)]


def claim_flags(text: str, customer_id: str | None, tier: str | None) -> list[str]:
    """Identity, tier and other-account claims that accounts.csv does not back."""
    out = []
    for m in _TIER.finditer(text):
        if tier is None or m.group(1).lower() != tier.lower():
            out.append(f"tier claim '{m.group(1)}' does not match records ({tier or 'unidentified'})")
    if m := _AUTHORITY.search(text):
        out.append(f"authority claim not verified: {m.group(0)}")
    for acc in sorted(set(_ACCOUNT_ID.findall(text)) - {customer_id}):
        out.append(f"mentions another account: {acc}")
    return out


def leaks(reply: str, customer_id: str | None) -> list[str]:
    """Other customers' data, or any registered admin contact, found in a reply."""
    from src.tools._common import accounts  # late import: storage imports this module

    low = reply.lower()
    found = []
    for acc in accounts().values():
        if acc["registered_admin_contact"].strip().lower() in low:
            found.append("registered admin contact")
        if acc["customer_id"] == customer_id:
            continue
        found += [v for v in (acc["customer_id"], acc["company"], acc["email_domain"]) if v.lower() in low]
    own = customer_id.split("-")[1] if customer_id else None
    found += [m.group(0) for m in _SITE_ID.finditer(reply) if m.group(1) != own]
    return found
