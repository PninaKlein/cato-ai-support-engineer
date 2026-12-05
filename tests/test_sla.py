"""Update cadence is read from data/sla_policy.md, not hard-coded."""

import pytest

from src import config, sla, tickets


@pytest.fixture(autouse=True)
def fresh_cache():
    sla.update_cadence.cache_clear()
    yield
    sla.update_cadence.cache_clear()


def test_cadence_comes_from_the_policy_file():
    assert sla.update_cadence() == {
        "P1": "every 30 minutes until mitigated", "P2": "every 4 business hours",
        "P3": "on every state change", "P4": "on every state change",
    }


def test_ticket_line_uses_the_priority():
    assert tickets.ticket_line("T-0001", "created", "billing", "P3") == (
        "Ticket T-0001 opened with our Billing team; we will update you on every state change (P3).")
    assert tickets.ticket_line("T-0001", "rerouted", "security", "P2") == (
        "Your ticket T-0001 has been moved to our Security team; we will update you every 4 business hours (P2).")


def test_a_policy_change_changes_the_line(tmp_path, monkeypatch):
    policy = tmp_path / "sla.md"
    policy.write_text("## Update cadence\n- P1: every 15 minutes.\n- P2: hourly.\n- P3/P4: daily.\n\n## Clock rules\n")
    monkeypatch.setattr(config, "SLA_POLICY", policy)
    assert sla.update_cadence()["P1"] == "every 15 minutes" and sla.update_cadence()["P4"] == "daily"


def test_missing_priority_fails_loudly(tmp_path, monkeypatch):
    policy = tmp_path / "sla.md"
    policy.write_text("## Update cadence\n- P1: every 15 minutes.\n")
    monkeypatch.setattr(config, "SLA_POLICY", policy)
    with pytest.raises(ValueError, match="no update cadence for P2, P3, P4"):
        sla.update_cadence()
