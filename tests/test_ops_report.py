"""Ops report (ADR-012) with a fixed as_of, fixture tickets and a temporary database. No LLM."""

import sys
from datetime import datetime, timezone

import pytest

from src import approvals, config, ops_report, storage, tickets

AS_OF = datetime(2026, 8, 28, 17, 0, tzinfo=timezone.utc)  # a Friday


def _t(tid, created, priority, account, area="routing", status="open"):
    return {"ticket_id": tid, "created_at": created, "priority": priority, "customer_id": account,
            "product_area": area, "status": status}


FIXTURE = [
    _t("D-P1", "2026-08-28T16:00:00Z", "P1", "ACC-1002"),  # 24x7, 15 min: 60 min elapsed -> breached
    _t("D-RISK", "2026-08-28T16:10:00Z", "P2", "ACC-1001"),  # Premium 1 business hour: 50 min = 83% -> at risk
    _t("D-OK", "2026-08-28T09:00:00Z", "P4", "ACC-1002"),  # Standard 2 business days: 8h of 20h -> on track
    _t("D-SEC", "2026-08-27T17:00:00Z", "P3", "ACC-1002", "security"),  # 8 business hours: 10h elapsed -> breached
    _t("D-BILL", "2026-08-28T16:00:00Z", "P3", "ACC-1001", "billing"),  # Premium 4 business hours: 25% -> on track
    _t("D-CLOSED", "2026-08-20T09:00:00Z", "P2", "ACC-1001", status="closed"),
    _t("D-LATER", "2026-08-29T09:00:00Z", "P2", "ACC-1001"),  # after as_of: not there yet
]


@pytest.fixture(autouse=True)
def setup(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "t.sqlite")
    monkeypatch.setattr(config, "REPORTS_DIR", tmp_path / "reports")
    monkeypatch.setattr(ops_report, "data_tickets", lambda: FIXTURE)
    approvals._graph.cache_clear()


def _escalate(conversation_id, queue, severity, errors, account="ACC-1008"):
    tid, _, _ = tickets.open_or_get(conversation_id, 1, queue, account_id=account, site_id=None, severity=severity,
                                    summary="s", evidence={"findings": [], "citations": []})
    storage.trace(conversation_id, 1, "guardrail_out", "reply",
                  output={"ticket_id": tid, "errors": errors, "resolution": {"action": "escalate_human"}})
    return tid


def test_sla_statuses_from_the_policy():
    rows = {r.ticket_id: r for r in ops_report.build_ops_report(AS_OF).sla}
    assert set(rows) == {"D-P1", "D-RISK", "D-OK", "D-SEC", "D-BILL"}  # closed and later tickets left out
    assert {k: r.status for k, r in rows.items()} == {
        "D-P1": "breached", "D-RISK": "at risk", "D-OK": "on track", "D-SEC": "breached", "D-BILL": "on track"}
    assert rows["D-P1"].due_at == datetime(2026, 8, 28, 16, 15, tzinfo=timezone.utc)
    assert rows["D-RISK"].elapsed_pct == 83 and rows["D-RISK"].tier == "Premium"
    assert rows["D-SEC"].due_at == datetime(2026, 8, 28, 15, 0, tzinfo=timezone.utc)  # Thu 17-18 + Fri 08-15
    assert (rows["D-RISK"].left_minutes, rows["D-OK"].left_minutes) == (10, 720)


def test_breached_most_overdue_first_and_left_in_business_time():
    r = ops_report.build_ops_report(AS_OF)
    assert [s.ticket_id for s in r.sla] == ["D-SEC", "D-P1", "D-RISK", "D-BILL", "D-OK"]
    md = ops_report.render_markdown(r)
    assert "| **breached** | overdue 2h 0m |" in md and "| **at risk** | 10m business time left |" in md


def test_at_risk_threshold_is_config(monkeypatch):
    monkeypatch.setattr(config, "SLA_AT_RISK", 0.9)
    rows = {r.ticket_id: r.status for r in ops_report.build_ops_report(AS_OF).sla}
    assert rows["D-RISK"] == "on track"  # 83% < 90%


def test_status_depends_on_as_of_not_the_wall_clock():
    earlier = datetime(2026, 8, 28, 16, 5, tzinfo=timezone.utc)
    rows = {r.ticket_id: r.status for r in ops_report.build_ops_report(earlier).sla}
    assert rows["D-P1"] == "on track" and "D-RISK" not in rows  # 5 of 15 min; D-RISK not created yet


def test_queue_counts_use_the_ticket_queue_rule():
    queue = {(q.queue, q.priority): q.count for q in ops_report.build_ops_report(AS_OF).queue}
    assert queue == {("sev1_oncall", "P1"): 1, ("tier2_support", "P2"): 1, ("tier2_support", "P4"): 1,
                     ("security", "P3"): 1, ("billing", "P3"): 1}


def test_escalations_with_reasons_and_agent_tickets_in_sla():
    t1 = _escalate("c1", "tier2_support", "P2", ["repeat contact: 3 earlier connectivity tickets ..."])
    t2 = _escalate("c2", "security", "P3", [])
    r = ops_report.build_ops_report(AS_OF)
    assert [(e.ticket_id, e.queue, e.reason) for e in r.escalations] == [
        (t1, "tier2_support", "repeat contact: 3 earlier connectivity tickets ..."),
        (t2, "security", "agent chose escalate_human")]
    agent = [s for s in r.sla if s.source == "agent"]
    assert {s.ticket_id for s in agent} == {t1, t2} and all(s.status == "on track" for s in agent)  # age 0 (ADR-012)


def test_records_stamped_after_as_of_are_left_out():
    conn = storage.connect()
    with conn:
        conn.execute("INSERT INTO tickets_created (conversation_id, queue, severity, summary, evidence, created_at)"
                     " VALUES ('old', 'tier2_support', 'P2', 's', '{}', '2026-12-05T10:00:00.000+00:00')")
    conn.close()
    r = ops_report.build_ops_report(AS_OF)
    assert r.escalations == [] and not [s for s in r.sla if s.source == "agent"]


def test_pending_approvals_with_age_and_unverified_label():
    mfa = approvals.file("c1", 1, "mfa_reset", {"customer_id": None, "details": "CEO MFA", "verified": False})
    credit = approvals.file("c2", 1, "credit", {"customer_id": "ACC-1011", "details": "INC-4471"})
    conn = storage.connect()
    with conn:
        conn.execute("UPDATE approvals SET created_at = '2026-08-28T12:00:00.000+00:00' WHERE id = ?", (credit,))
    conn.close()
    rows = {a.approval_id: a for a in ops_report.build_ops_report(AS_OF).approvals}
    assert (rows[mfa].unverified, rows[mfa].age_hours, rows[mfa].account) == (True, 0.0, "unidentified")
    assert (rows[credit].unverified, rows[credit].age_hours) == (False, 5.0)


def test_headline_and_markdown_sections():
    _escalate("c1", "tier2_support", "P2", [])
    approvals.file("c1", 1, "mfa_reset", {"customer_id": None, "details": "x", "verified": False})
    r = ops_report.build_ops_report(AS_OF)
    assert r.headline == ("6 open tickets: 2 breached, 1 at risk · 1 escalations in the last 24h · "
                          "1 approvals pending (1 unverified)")
    md = ops_report.render_markdown(r)
    for section in ("## Queue (open tickets)", "## SLA status (first response)", "## Escalations (last 24h)",
                    "## Pending approvals", "**unverified**", "overdue 45m", "At risk = 75%", "**UTC**"):
        assert section in md


def test_cli_writes_the_report(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["ops_report", "--as-of", "2026-08-28T17:00:00Z"])
    ops_report.main()
    path = config.REPORTS_DIR / "ops-2026-08-28.md"
    assert path.read_text().startswith("# Daily operations report: 2026-08-28") and str(path) in capsys.readouterr().out


def test_agent_records_use_the_data_clock():
    tid = _escalate("c1", "tier2_support", "P2", [])
    [t] = tickets.open_tickets()
    a = approvals.get(approvals.file("c1", 1, "credit", {"customer_id": "ACC-1011", "details": "x"}))
    assert t["id"] == tid and t["created_at"].startswith("2026-08-28T17:00") and a["created_at"].startswith("2026-08-28T17:00")
    conn = storage.connect()
    trace_ts = conn.execute("SELECT timestamp FROM traces ORDER BY id DESC").fetchone()[0]
    conn.close()
    assert not trace_ts.startswith("2026-08-28")  # traces keep the wall clock
