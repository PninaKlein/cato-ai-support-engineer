"""Update cadence is read from data/sla_policy.md, not hard-coded."""

from datetime import datetime, timezone

import pytest

from src import config, sla, tickets


@pytest.fixture(autouse=True)
def fresh_cache():
    sla.update_cadence.cache_clear()
    sla.policy.cache_clear()
    yield
    sla.update_cadence.cache_clear()
    sla.policy.cache_clear()


def test_cadence_comes_from_the_policy_file():
    assert sla.update_cadence() == {
        "P1": "every 30 minutes until mitigated", "P2": "every 4 business hours",
        "P3": "on every state change", "P4": "on every state change",
    }


def test_ticket_line_uses_the_priority():
    assert tickets.ticket_line("T-0001", "created", "billing", "P3") == (
        "I've passed this to our billing team (reference T-0001); we'll update you on every state change.")
    assert tickets.ticket_line("T-0001", "rerouted", "security", "P2") == (
        "I've moved your request (reference T-0001) to our security team; we'll update you every 4 business hours.")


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


def test_first_response_targets_and_business_hours_from_the_file():
    p = sla.policy()
    assert p.hours == (8, 18) and p.exceptions == [("performance", "Premium", 480)]
    assert p.first_response["P1"]["Standard"] == sla.Target(15, business=False)  # 24x7
    assert p.first_response["P2"]["Standard"] == sla.Target(240, business=True)
    assert p.first_response["P4"]["Standard"] == sla.Target(1200, business=True)  # 2 business days of 10h


def test_premium_performance_exception():
    assert sla.first_response_target("P4", "Standard", "performance").minutes == 1200  # Premium only
    assert sla.first_response_target("P4", "Premium", "performance").minutes == 480


def test_due_time_skips_the_weekend():
    friday_5pm = datetime(2026, 8, 21, 17, 0, tzinfo=timezone.utc)
    assert sla.due_at(friday_5pm, sla.first_response_target("P3", "Standard")) == datetime(2026, 8, 24, 15, 0, tzinfo=timezone.utc)
    monday = datetime(2026, 8, 24, 9, 0, tzinfo=timezone.utc)
    assert sla.elapsed_minutes(friday_5pm, monday, business=True) == 120  # Fri 17-18 + Mon 08-09
