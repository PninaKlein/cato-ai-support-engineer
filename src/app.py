"""Demo UI (ADR-009): Chat and Approvals tabs over run_turn() and the approvals store.

Run: python -m streamlit run src/app.py
"""

import json
import uuid

import streamlit as st

from src import approvals, config, tickets
from src.graph import run_turn
from src.ops_report import build_ops_report, render_markdown
from src.steps import table, turn_steps
from src.tools import find_account_by_email, list_sites, trace_context

REVIEWER = "demo-reviewer"


@st.cache_data
def emails() -> list[str]:
    """Scenario requesters first (only their email is read), then ticket requesters."""
    def read(path, key="requester_email"):
        return [json.loads(line)[key] for line in path.read_text().splitlines() if line.strip()]

    return list(dict.fromkeys(read(config.DATA_DIR / "eval" / "scenarios.jsonl") + sorted(set(read(config.TICKETS_JSONL)))))


@st.cache_data
def account(email: str) -> dict | None:
    """Looked up through the typed tools; never shows the registered admin contact."""
    trace_context.set(("ui", 0))
    match = find_account_by_email(email=email)
    if not match.ok:
        return None
    a = match.data.account
    sites = list_sites(customer_id=a.customer_id)
    return {
        "customer_id": a.customer_id, "company": a.company, "tier": a.tier,
        "sites": [{"site": s.site_id, "name": s.name, "type": s.connection_type, "status": s.status}
                  for s in (sites.data.sites if sites.ok else [])],
    }


def new_conversation() -> None:
    st.session_state.conversation_id = f"ui-{uuid.uuid4().hex[:8]}"
    st.session_state.messages = []


def decide(approval: dict, approve: bool) -> None:
    details = st.session_state[f"details-{approval['id']}"]
    if not approve:
        approvals.decide(approval["id"], "rejected", REVIEWER)
    elif details != approval["payload"]["details"]:
        approvals.decide(approval["id"], "edited", REVIEWER, payload=approval["payload"] | {"details": details})
    else:
        approvals.decide(approval["id"], "approved", REVIEWER)


def show_reply(m: dict) -> None:
    r = m["result"]
    st.markdown(r.reply)
    if r.citations:
        cols = st.columns(len(r.citations))
        for col, c in zip(cols, r.citations):
            url = r.sources.get(c, "")
            if url.startswith("http"):
                col.link_button(c, url, width="stretch")
            elif url:
                with col.popover(c, width="stretch"):
                    st.markdown((config.ROOT / url).read_text())
            else:
                col.button(c, disabled=True, key=f"{r.conversation_id}-{r.turn}-{c}", width="stretch")
    status = f"Action: **{r.action}**"
    if r.approval_id:
        status += f" · approval {r.approval_id} pending"
    if r.ticket_id:
        status += f" · ticket {r.ticket_id}"
    status += " · flags: " + ("; ".join(r.flags) if r.flags else "none")
    if r.errors:
        status += " · issues: " + "; ".join(r.errors)
    st.caption(status)
    with st.expander("Diagnostics"):
        d = r.diagnostics
        if d is None or (not d.evidence and not d.note):
            st.write("No telemetry checked.")
        else:
            if d.note:
                st.write(d.note)
            for f in d.findings + d.history:
                st.markdown(f"- {f}")
            if d.evidence:
                st.dataframe([{"tool": e.tool, "ok": e.ok, "error": e.error or ""} for e in d.evidence], hide_index=True)
    with st.expander("Steps"):
        st.dataframe(table(m["steps"]), hide_index=True, width="stretch")


def chat_tab(email: str) -> None:
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            if m["role"] == "user":
                st.markdown(m["text"])
            else:
                show_reply(m)
    if prompt := st.chat_input("Describe your issue"):
        conversation_id = st.session_state.conversation_id
        st.session_state.messages.append({"role": "user", "text": prompt})
        with st.spinner("Working on it..."):
            try:
                r = run_turn(conversation_id, email, prompt)
            except Exception as e:  # the graph degrades on its own; this is the last resort
                st.session_state.messages.pop()
                st.error(f"Sorry, something went wrong ({type(e).__name__}). Please try again.")
                return
        st.session_state.messages.append(
            {"role": "assistant", "result": r, "steps": turn_steps(conversation_id, r.turn)}
        )
        st.rerun()


def approvals_tab() -> None:
    pending = approvals.pending()
    if not pending:
        st.info("No pending approvals.")
    for a in pending:
        p = a["payload"]
        with st.container(border=True):
            label = " · :red[**unverified**: confirm with the registered admin first]" if p.get("verified") is False else ""
            st.markdown(f"**{a['action']}** · {p['customer_id'] or 'unidentified sender'} · "
                        f"{a['created_at'][:19].replace('T', ' ')} UTC{label}")
            st.caption(f"{a['id']} · requested by {p['requester_email']} in {a['conversation_id']} (turn {a['turn']})")
            st.text_area("Details (edit before approving if needed)", p["details"], key=f"details-{a['id']}")
            left, right = st.columns(2)
            left.button("Approve", key=f"approve-{a['id']}", type="primary", on_click=decide, args=(a, True),
                        width="stretch")
            right.button("Reject", key=f"reject-{a['id']}", on_click=decide, args=(a, False), width="stretch")
    done = approvals.decided()
    if done:
        st.subheader("Recent decisions")
        st.dataframe([{
            "id": a["id"], "kind": a["action"], "account": a["payload"]["customer_id"] or "unidentified",
            "status": a["status"],
            "original details": a["payload"]["details"],
            "edited details": (a["edited_payload"] or {}).get("details", ""),
            "executed": bool(a["executed_at"]),
        } for a in done], hide_index=True, width="stretch")


def tickets_tab() -> None:
    rows = tickets.open_tickets()
    if not rows:
        st.info("No open tickets.")
        return
    st.dataframe([{
        "id": t["id"], "queue": t["queue"], "severity": t["severity"], "account": t["account_id"] or "unidentified",
        "site": t["site_id"] or "", "summary": t["summary"],
        "findings": "; ".join(t["evidence"]["findings"]), "citations": ", ".join(t["evidence"]["citations"]),
        "created": t["created_at"][:19].replace("T", " "),
    } for t in rows], hide_index=True, width="stretch")


def main() -> None:
    st.set_page_config(page_title="Cato AI Support Engineer", layout="wide")
    if "conversation_id" not in st.session_state:
        new_conversation()
    with st.sidebar:
        st.header("Log in as")
        email = st.selectbox("Customer email (simulated login)", emails(), key="email", on_change=new_conversation)
        acc = account(email)
        if acc:
            st.subheader(acc["company"])
            left, right = st.columns(2)
            left.metric("Account", acc["customer_id"])
            right.metric("Tier", acc["tier"])
            st.dataframe(acc["sites"], hide_index=True)
        else:
            st.warning("Not identified: no account matches this email domain.")
        st.caption("Account and tier come from accounts.csv, never from the chat.")
        st.button("New conversation", on_click=new_conversation, width="stretch")
        st.caption(f"Conversation {st.session_state.conversation_id}")
    st.title("Cato AI Support Engineer")
    chat, review, queue, ops = st.tabs(
        ["Chat", f"Approvals ({len(approvals.pending())})", f"Tickets ({len(tickets.open_tickets())})", "Ops report"])
    with chat:
        chat_tab(email)
    with review:
        approvals_tab()
    with queue:
        tickets_tab()
    with ops:  # same function and content as reports/ops-<date>.md (ADR-012)
        st.markdown(render_markdown(build_ops_report(config.NOW)))


main()
