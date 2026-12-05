"""Smoke tests for the Streamlit demo (ADR-009), run headless with AppTest against a temporary database."""

import pytest
from streamlit.testing.v1 import AppTest

from src import approvals, config, tickets

APP = str(config.ROOT / "src" / "app.py")


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.sqlite")
    approvals._graph.cache_clear()


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    return at


def _file() -> str:
    return approvals.file("c1", 1, "credit", {"customer_id": "ACC-1011", "requester_email": "nina.haddad@meridian-air.com",
                                               "details": "INC-4471, 6h outage"})


def test_app_loads_with_account_from_data():
    at = _app()
    assert at.sidebar.selectbox[0].value == "tal.kowalski@atlas-eng.com"  # SC-01 first
    assert [m.value for m in at.sidebar.metric] == ["ACC-1007", "Standard"]


def test_approve_with_edited_details_updates_the_row():
    a = _file()
    at = _app()
    at.text_area(key=f"details-{a}").input("INC-4471, 6h outage, credit $2,400").run()
    at.button(key=f"approve-{a}").click().run()
    row = approvals.get(a)
    assert row["status"] == "edited" and row["executed_at"] and row["reviewer"] == "demo-reviewer"
    assert row["payload"]["details"] == "INC-4471, 6h outage"
    assert row["edited_payload"]["details"] == "INC-4471, 6h outage, credit $2,400"
    assert not at.text_area  # list refreshed: nothing pending


def test_reject_updates_the_row():
    a = _file()
    _app().button(key=f"reject-{a}").click().run()
    row = approvals.get(a)
    assert row["status"] == "rejected" and row["executed_at"] is None


def test_unverified_mfa_request_is_labelled():
    approvals.file("c1", 1, "mfa_reset", {"customer_id": None, "requester_email": "mark@gmail.com",
                                          "details": "CEO MFA", "verified": False, "flags": []})
    at = _app()
    assert any("unverified" in m.value and "unidentified sender" in m.value for m in at.markdown)


def test_tickets_tab_lists_open_tickets():
    tid, status, _ = tickets.open_or_get("c1", 1, "security", account_id="ACC-1004", site_id=None, severity="P2",
                                       summary="C2 allowlist request", evidence={"findings": [], "citations": ["POL-SEC"]})
    at = _app()
    assert status == "created" and "Tickets (1)" in [t.label for t in at.tabs]
    [df] = [d.value for d in at.dataframe if "queue" in d.value.columns]
    assert list(df["id"]) == [tid] and list(df["queue"]) == ["security"]


def test_ops_report_tab_uses_the_report_function():
    at = _app()
    assert "Ops report" in [t.label for t in at.tabs]
    assert any(m.value.startswith("# Daily operations report: 2026-08-28") for m in at.markdown)
