"""Display of citations in the UI: numbered markers in the reply, a numbered source list below it.

Display only: the stored reply and `TurnResult.citations` keep the exact ids (evals, guardrails, traces).
"""

import re

from src.agents.state import SourceRef

TELEMETRY = {
    "telemetry:bgp_status": "BGP status", "telemetry:events": "Events", "telemetry:ipsec_status": "IPsec status",
    "telemetry:link_quality": "Link quality", "telemetry:site_status": "Site status",
    "telemetry:clients": "Client diagnostics", "telemetry:sites": "Sites", "tickets": "Ticket history",
    "accounts": "Account",
}
# A bracketed group the model wrote around citation ids: "(slug)", "[slug]", "(telemetry:x, slug)".
_GROUP = re.compile(r" ?[\[(]([^\[\]()\n]{2,300})[\])]")
_ID = re.compile(r"^(telemetry:[a-z_]+|POL-[A-Z0-9]+|[a-z0-9]+(?:-[a-z0-9]+){2,}|tickets|accounts)$")


def anchor(section: str) -> str:
    """The KB's heading id: lowercase, each run of other characters becomes '-'."""
    return re.sub(r"[^a-z0-9]+", "-", section.lower()).strip("-")


def entries(citations: list[str], refs: dict[str, SourceRef]) -> list[dict]:
    """One numbered entry per cited source, in citation order."""
    out = []
    for n, cid in enumerate(citations, 1):
        ref = refs.get(cid)
        if cid in TELEMETRY or cid.startswith("telemetry:"):
            out.append({"n": n, "id": cid, "kind": "telemetry", "label": TELEMETRY.get(cid, cid) + " (telemetry)",
                        "url": None, "sections": []})
        elif ref and ref.url.startswith("http"):
            section = next((s for s in ref.sections if s != ref.title), None)
            out.append({"n": n, "id": cid, "kind": "kb", "label": ref.title + (f" › {section}" if section else ""),
                        "url": ref.url + (f"#{anchor(section)}" if section else ""), "sections": ref.sections})
        else:
            out.append({"n": n, "id": cid, "kind": "policy", "label": ref.title if ref else cid,
                        "url": None, "path": ref.url if ref else None, "sections": ref.sections if ref else []})
    return out


def escape(text: str) -> str:
    """Markdown in Streamlit treats $...$ as math; '$3,600' must stay money."""
    return text.replace("$", "\\$")


def render(reply: str, items: list[dict]) -> str:
    """The reply with citation ids replaced by numbered markers (links for KB sources): bracketed groups first, then
    ids written bare. Ids the guardrail dropped are removed from bracketed groups; other brackets are left as written.
    A cited source the text never mentions gets its marker at the end, so every listed source appears inline."""
    by_id = {e["id"]: e for e in items}

    def marker(e: dict) -> str:
        return f"[\\[{e['n']}\\]]({e['url']})" if e["url"] else f"\\[{e['n']}\\]"

    def replace(m: re.Match) -> str:
        tokens = [t.strip() for t in re.split(r"[,;]", m.group(1)) if t.strip()]
        if not tokens or not all(t in by_id or _ID.match(t) for t in tokens):
            return m.group(0)
        cited = [by_id[t] for t in dict.fromkeys(tokens) if t in by_id]
        return " " + "".join(marker(e) for e in cited) if cited else ""

    out = _GROUP.sub(replace, escape(reply))
    for e in items:  # ids written without brackets ("per POL-CREDIT"); whole tokens only
        out = re.sub(rf"(?<![\w:/#.-]){re.escape(e['id'])}(?![\w-])", marker(e), out)
    missing = [e for e in items if f"\\[{e['n']}\\]" not in out]
    return out.rstrip() + (" " + "".join(marker(e) for e in missing) if missing else "")
