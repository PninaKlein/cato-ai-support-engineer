"""One turn's steps for the UI, read from the traces table (ADR-008): nodes in order, each with its sub-steps."""

import json

from src import storage


def _detail(step: str, kind: str, out: dict | None, error) -> str:
    if error:
        return f"error: {error}"
    out = out or {}
    if kind == "llm":
        reason, retries = out.get("fallback_reason"), out.get("retries") or []
        text = f"model: {out.get('model')}"
        if retries:
            text += f" (retried {len(retries)}×: {', '.join(sorted(set(retries)))})"
        return text + (f" (fallback: {reason})" if reason else "")
    if kind == "tool":
        return "ok"
    if kind == "retrieval":
        return f"{len(out['hits'])} hits" + (" (below threshold)" if out["below_threshold"] else "")
    if step == "guardrail_in":
        who = out.get("identity") or {}
        return f"account {who.get('customer_id', 'not identified')} {who.get('tier', '')}; flags: {out.get('flags') or 'none'}"
    if step == "triage":
        t = out["triage"]
        source = f" ({out['site_source'].replace('_', ' ')})" if out.get("site_source") else ""
        area = " (from previous turn)" if out.get("area_source") == "previous_turn" else ""
        return f"{t['product_area']}{area} · {t['priority']} · site {t['site_id']}{source} · {t['summary']}"
    if step == "diagnostics":
        d = out["diagnostics"]
        return "findings: " + ("; ".join(d["findings"] + d.get("history", [])) or d.get("note") or "none")
    if step == "knowledge":
        k = out["knowledge"]
        return f"{k['status']}; chunks: {', '.join(dict.fromkeys(h['chunk_id'] for h in k['hits'])) or 'none'}"
    if step == "resolution":
        r = out["resolution"]
        return f"action {r['action']}; cites {', '.join(r['citations']) or 'nothing'}"
    if step == "guardrail_out":
        r = out["resolution"]
        extra = f"; approval {out['approval_id']}" if out.get("approval_id") else ""
        extra += f"; ticket {out['ticket_id']}" if out.get("ticket_id") else ""
        return f"action {r['action']}; issues: {'; '.join(out.get('errors') or []) or 'none'}{extra}"
    return ""


def turn_steps(conversation_id: str, turn: int) -> list[dict]:
    """Nodes in order. Tool, LLM and search rows are written before their node's row, so each node gets the
    rows since the previous node as `sub`; a node's duration includes them."""
    conn = storage.connect()
    try:
        rows = conn.execute(
            "SELECT step, kind, output, error, latency_ms FROM traces WHERE conversation_id = ? AND turn = ? ORDER BY id",
            (conversation_id, turn),
        ).fetchall()
    finally:
        conn.close()
    nodes, sub = [], []
    for step, kind, out, err, ms in rows:
        item = {"step": step, "kind": kind, "ms": ms,
                "detail": _detail(step, kind, json.loads(out) if out else None, json.loads(err) if err else None)}
        if kind in ("agent", "reply"):
            nodes.append(item | {"sub": sub})
            sub = []
        else:
            sub.append(item)
    return nodes + sub


def table(nodes: list[dict]) -> list[dict]:
    """Flat rows for display: each node, then its sub-steps indented."""
    rows = []
    for n in nodes:
        rows.append({"step": n["step"], "node ms (includes sub-steps)": n["ms"], "sub-step ms": None, "detail": n["detail"]})
        rows += [{"step": f"   ↳ {s['kind']}: {s['step']}", "node ms (includes sub-steps)": None,
                  "sub-step ms": s["ms"], "detail": s["detail"]} for s in n.get("sub", [])]
    return rows
