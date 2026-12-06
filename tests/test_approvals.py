"""Offline tests for the approval graph (ADR-003, ADR-007): interrupt, decisions, restart."""

import pytest

from src import approvals, config


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.sqlite")
    approvals._graph.cache_clear()


def _file():
    return approvals.file("c1", 1, "credit", {"customer_id": "ACC-1011", "details": "INC-4471"})


def test_filed_request_waits_until_approved():
    a = _file()
    assert approvals.get(a)["status"] == "pending" and approvals.get(a)["executed_at"] is None
    row = approvals.decide(a, "approved", reviewer="billing@cato")
    assert row["status"] == "approved" and row["reviewer"] == "billing@cato" and row["executed_at"]
    assert approvals.pending() == []


def test_rejected_request_is_never_executed():
    row = approvals.decide(_file(), "rejected", reviewer="r", note="no qualifying outage")
    assert row["status"] == "rejected" and row["note"] == "no qualifying outage" and row["executed_at"] is None


def test_edit_keeps_original_and_edited_payloads():
    row = approvals.decide(_file(), "edited", reviewer="r", payload={"details": "INC-4471, $2,400"})
    assert row["payload"] == {"customer_id": "ACC-1011", "details": "INC-4471"}
    assert row["edited_payload"] == {"details": "INC-4471, $2,400"} and row["executed_at"]
    assert [a["id"] for a in approvals.decided()] == [row["id"]]


def test_decision_after_restart_resumes_the_graph():
    a = _file()
    approvals._graph.cache_clear()  # new graph object, same SQLite file
    assert approvals.decide(a, "approved", reviewer="r")["executed_at"]


def test_execute_requires_approval_and_decisions_are_final():
    a = _file()
    with pytest.raises(PermissionError):
        approvals.execute(a)
    approvals.decide(a, "rejected", reviewer="r")
    with pytest.raises(ValueError, match="not pending"):
        approvals.decide(a, "approved", reviewer="r")


def test_customer_view_by_status():
    pending = approvals.get(_file())
    assert approvals.customer_view(pending) == {"approval_id": pending["id"], "kind": "credit", "status": "pending"}
    edited = approvals.decide(_file(), "edited", reviewer="r", payload={"details": "Approved: $600 credit memo"})
    assert approvals.customer_view(edited) | {} == {"approval_id": edited["id"], "kind": "credit", "status": "approved",
                                                   "details": "Approved: $600 credit memo"}
    rejected = approvals.decide(_file(), "rejected", reviewer="r", note="no qualifying outage")
    assert approvals.customer_view(rejected)["reviewer_note"] == "no qualifying outage"
    assert "details" not in approvals.customer_view(rejected)
    assert [a["id"] for a in approvals.for_conversation("c1")] == [pending["id"], edited["id"], rejected["id"]]
