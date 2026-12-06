"""Demo UI (ADR-009): Chat and Approvals tabs over run_turn() and the approvals store.

Run: python -m streamlit run src/app.py
"""

import json
import uuid

import streamlit as st

from src import approvals, citations, config, tickets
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
    st.session_state.notified = set()


def decision_notices(conversation_id: str) -> None:
    """Add a chat notice, once, for each request in this conversation that a reviewer has decided."""
    st.session_state.setdefault("notified", set())  # sessions opened before this feature
    for a in approvals.for_conversation(conversation_id):
        if a["status"] != "pending" and a["id"] not in st.session_state.notified:
            st.session_state.notified.add(a["id"])
            v = approvals.customer_view(a)
            text = f"Update on your {v['kind'].replace('_', ' ')} request {a['id']}: **{v['status']}**."
            if v.get("details"):
                text += f" {v['details']}"
            if v.get("reviewer_note"):
                text += f" Reviewer's note: {v['reviewer_note']}"
            st.session_state.messages.append({"role": "assistant", "notice": text})


def decide(approval: dict, approve: bool) -> None:
    details = st.session_state[f"details-{approval['id']}"]
    if not approve:
        approvals.decide(approval["id"], "rejected", REVIEWER)
    elif details != approval["payload"]["details"]:
        approvals.decide(approval["id"], "edited", REVIEWER, payload=approval["payload"] | {"details": details})
    else:
        approvals.decide(approval["id"], "approved", REVIEWER)


# What the agent is doing next, shown while a turn runs (run_turn reports each finished step).
NEXT_STEP = {
    "guardrail_in": "Understanding your request…", "triage": "Checking telemetry…",
    "diagnostics": "Searching the knowledge base…", "knowledge": "Drafting the reply…",
    "resolution": "Checking the reply…", "guardrail_out": "Done",
}


def show_sources(items: list[dict]) -> None:
    """Numbered sources under a reply: KB links open the cited section; policies open in a pop-over."""
    for e in items:
        if e["kind"] == "kb":
            more = [s for s in e["sections"][1:] if s not in e["label"]]
            st.markdown(f"**[{e['n']}]** [{citations.escape(e['label'])}]({e['url']})")
            if more:
                st.caption(f"also used: {', '.join(more)}")
        elif e["kind"] == "policy" and e.get("path"):
            with st.popover(f"[{e['n']}] {e['label']}"):
                st.markdown(citations.escape((config.ROOT / e["path"]).read_text()))
        else:
            st.markdown(f"**[{e['n']}]** {e['label']}")


def show_reply(m: dict) -> None:
    r = m["result"]
    items = citations.entries(r.citations, r.refs)
    st.markdown(citations.render(r.reply, items))
    if items:
        st.markdown("**Sources**")
        show_sources(items)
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
    decision_notices(st.session_state.conversation_id)
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            if m["role"] == "user":
                st.markdown(citations.escape(m["text"]))
            elif "notice" in m:
                st.info(citations.escape(m["notice"]))
            else:
                show_reply(m)
    if prompt := st.chat_input("Describe your issue"):
        conversation_id = st.session_state.conversation_id
        st.session_state.messages.append({"role": "user", "text": prompt})
        with st.chat_message("user"):  # visible at once, while the agent works
            st.markdown(citations.escape(prompt))
        with st.chat_message("assistant"):
            with st.status("Checking your account…") as progress:
                try:
                    r = run_turn(conversation_id, email, prompt,
                                 on_step=lambda node: progress.update(label=NEXT_STEP.get(node, "Working on it…")))
                except Exception as e:  # the graph degrades on its own; this is the last resort
                    st.session_state.messages.pop()
                    progress.update(label="Something went wrong", state="error")
                    st.error(f"Sorry, something went wrong ({type(e).__name__}). Please try again.")
                    return
                progress.update(label="Done", state="complete")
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
            st.caption("Visible to the customer once approved: they receive these details as the approval memo.")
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
