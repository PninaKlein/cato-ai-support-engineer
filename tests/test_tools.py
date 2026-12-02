"""Offline tests for src/tools/ against the real data bundle, with a temporary trace DB."""

import json
import time
from datetime import timedelta

import pytest

from src import config, storage
from src.tools import (
    find_account_by_email,
    get_account,
    get_bgp_status,
    get_client_diagnostics,
    get_events,
    get_ipsec_status,
    get_link_quality,
    get_site_status,
    get_ticket_history,
    list_sites,
    trace_context,
)
from src.tools._common import Args, sites, tool


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.sqlite")


def _traces() -> list[dict]:
    conn = storage.connect()
    conn.row_factory = lambda c, r: {d[0]: v for d, v in zip(c.description, r)}
    try:
        return conn.execute("SELECT * FROM traces ORDER BY id").fetchall()
    finally:
        conn.close()


# --------------------------------------------------------------------------- accounts


def test_get_account():
    r = get_account(customer_id="ACC-1007")
    assert r.ok and r.source == "accounts"
    assert r.data.company == "Atlas Engineering" and r.data.tier in ("Premium", "Standard")


@pytest.mark.parametrize(
    "email, admin",
    [
        ("sysadmin@atlas-eng.com", True),
        ("  SysAdmin@Atlas-Eng.com ", True),  # case and spaces don't matter
        ("sam.dubois@atlas-eng.com", False),  # right domain, not the registered admin
    ],
)
def test_find_account_by_email_flags_exact_registered_admin(email, admin):
    r = find_account_by_email(email=email)
    assert r.ok and r.data.account.customer_id == "ACC-1007"
    assert r.data.is_registered_admin is admin


def test_find_account_by_email_unknown_domain_is_not_found():
    r = find_account_by_email(email="it.support.cobalt@gmail.com")
    assert not r.ok and r.error.code == "not_found"


def test_ticket_history_shows_repeat_contacts_oldest_first():
    r = get_ticket_history(customer_id="ACC-1008")
    assert r.ok
    chicago = [t for t in r.data.tickets if t.site_id == "S-1008-01"]
    assert len(chicago) >= 3  # Grace Novak's repeat contacts about the same drops
    dates = [t.created_at for t in r.data.tickets]
    assert dates == sorted(dates)


# --------------------------------------------------------------------------- bad args / unknown ids


@pytest.mark.parametrize(
    "fn, kwargs",
    [
        (get_account, {"customer_id": "1007"}),
        (get_account, {"customer_id": "ACC-1007", "tier": "Premium"}),  # unknown argument
        (get_account, {}),
        (find_account_by_email, {"email": "not-an-email"}),
        (get_client_diagnostics, {"customer_id": "ACC-1006", "user_email": "../sites.json"}),
        (get_site_status, {"customer_id": "ACC-1007", "site_id": "../../etc"}),
        (get_link_quality, {"customer_id": "ACC-1007", "site_id": "S-1007-01", "window_hours": 25}),
        (get_events, {"customer_id": "ACC-1007", "site_id": "S-1007-01", "window_hours": 0}),
        (get_events, {"customer_id": "ACC-1007", "site_id": "S-1007-01", "event_type": "Nope"}),
    ],
)
def test_bad_args_return_invalid_args(fn, kwargs):
    r = fn(**kwargs)
    assert not r.ok and r.error.code == "invalid_args" and r.data is None


@pytest.mark.parametrize(
    "fn, kwargs",
    [
        (get_account, {"customer_id": "ACC-9999"}),
        (get_ticket_history, {"customer_id": "ACC-9999"}),
        (list_sites, {"customer_id": "ACC-9999"}),
        (get_site_status, {"customer_id": "ACC-1007", "site_id": "S-9999-01"}),
        (get_client_diagnostics, {"customer_id": "ACC-1006", "user_email": "nobody@verdantfoods.com"}),
    ],
)
def test_unknown_ids_return_not_found(fn, kwargs):
    r = fn(**kwargs)
    assert not r.ok and r.error.code == "not_found"


def test_valid_site_without_that_data_returns_no_data():
    r = get_bgp_status(customer_id="ACC-1001", site_id="S-1001-01")
    assert not r.ok and r.error.code == "no_data"


# --------------------------------------------------------------------------- tenant scoping

SITE_TOOLS = [get_site_status, get_link_quality, get_events, get_bgp_status, get_ipsec_status]


@pytest.mark.parametrize("fn", SITE_TOOLS)
def test_site_tools_refuse_another_customers_site(fn):
    # S-1007-01 belongs to ACC-1007; ACC-1002 must not see it, and the error must look
    # the same as for a site that doesn't exist (no hint that it exists).
    other = fn(customer_id="ACC-1002", site_id="S-1007-01")
    missing = fn(customer_id="ACC-1002", site_id="S-9999-01")
    assert not other.ok and other.error.code == "not_found" and other.data is None
    assert other.error.message.replace("S-1007-01", "X") == missing.error.message.replace("S-9999-01", "X")


def test_list_sites_only_returns_own_sites():
    r = list_sites(customer_id="ACC-1008")
    assert r.ok and {s.site_id for s in r.data.sites} >= {"S-1008-01", "S-1008-02"}
    assert {s.customer_id for s in r.data.sites} == {"ACC-1008"}


def test_client_diagnostics_refuses_another_customer():
    assert get_client_diagnostics(customer_id="ACC-1006", user_email="hana.iyer@verdantfoods.com").ok
    r = get_client_diagnostics(customer_id="ACC-1002", user_email="hana.iyer@verdantfoods.com")
    assert not r.ok and r.error.code == "not_found"


# --------------------------------------------------------------------------- telemetry evidence


def test_every_site_and_client_file_loads():
    for site_id, site in sites().items():
        for fn in SITE_TOOLS:
            r = fn(customer_id=site["customer_id"], site_id=site_id)
            assert r.ok or r.error.code == "no_data", (fn.__name__, site_id, r.error)
    for path in (config.TELEMETRY_DIR / "clients").glob("*.json"):
        customer_id = json.loads(path.read_text())["customer_id"]
        assert get_client_diagnostics(customer_id=customer_id, user_email=path.stem).ok


def test_bgp_status_shows_prefix_exhaustion():
    r = get_bgp_status(customer_id="ACC-1007", site_id="S-1007-01")
    assert r.ok and r.source == "telemetry:bgp_status"
    n = r.data.neighbors[0]
    assert (n.routes_count, n.routes_limit, n.last_error) == (1024, 1024, "Hold Timer Expired")


def test_ipsec_status_shows_gcm_vs_cbc_and_keeps_extra_fields():
    r = get_ipsec_status(customer_id="ACC-1002", site_id="S-1002-03")
    data = r.model_dump()["data"]
    assert data["init_message_parameters"]["encryption"] == "AES GCM 256"
    assert data["peer_reported_parameters_from_pcap"]["child_sa_encryption"] == "AES CBC 256"


def test_link_quality_summary_separates_outages():
    r = get_link_quality(customer_id="ACC-1008", site_id="S-1008-02")  # Munich Bureau, down
    assert r.ok
    for link in r.data.links:
        assert link.samples == 289 and link.outage_samples > 0
        assert link.last.packet_loss_pct == 100.0
        assert link.latency_ms.avg > 0  # outage rows (latency 0) are excluded
        assert len(link.worst) == 5 and link.worst[0].packet_loss_pct == 100.0


def test_link_quality_window_filtering():
    r = get_link_quality(customer_id="ACC-1008", site_id="S-1008-02", window_hours=1)
    assert [link.samples for link in r.data.links] == [13, 13]  # 16:00..17:00 every 5 min


def test_events_window_and_type_filtering():
    month = get_events(customer_id="ACC-1007", site_id="S-1007-01", window_hours=720)
    day = get_events(customer_id="ACC-1007", site_id="S-1007-01", window_hours=24, event_type="Routing")
    assert month.ok and day.ok
    assert 0 < day.data.total <= month.data.total
    cutoff = (config.NOW - timedelta(hours=24)).isoformat().replace("+00:00", "Z")
    assert all(e.ts >= cutoff and e.event_type == "Routing" for e in day.data.events)
    assert any(e.bgp_disconnect_error_code == "Hold Timer Expired" for e in day.data.events)
    assert [e.ts for e in month.data.events] == sorted((e.ts for e in month.data.events), reverse=True)


def test_events_show_ha_version_mismatch():
    r = get_events(customer_id="ACC-1010", site_id="S-1010-01", event_type="Connectivity")
    assert any(e.sub_type == "HA Not Ready" and "26.0.18990" in e.message for e in r.data.events)


# --------------------------------------------------------------------------- timeout + traces


class _NoArgs(Args):
    pass


def test_slow_tool_returns_timeout(monkeypatch):
    monkeypatch.setattr(config, "TOOL_TIMEOUT_S", 0.05)

    @tool(_NoArgs, source="test")
    def slow(args):
        time.sleep(0.5)

    r = slow()
    assert not r.ok and r.error.code == "timeout"


def test_one_trace_row_per_call_including_failures():
    token = trace_context.set(("conv-1", 3))
    try:
        get_bgp_status(customer_id="ACC-1007", site_id="S-1007-01")
        get_account(customer_id="bad")
    finally:
        trace_context.reset(token)
    get_account(customer_id="ACC-1001")  # outside a conversation

    rows = _traces()
    assert len(rows) == 3
    ok, bad, outside = rows
    assert (ok["conversation_id"], ok["turn"], ok["step"], ok["kind"]) == ("conv-1", 3, "get_bgp_status", "tool")
    assert json.loads(ok["input"]) == {"customer_id": "ACC-1007", "site_id": "S-1007-01"}
    assert json.loads(ok["output"])["neighbors"][0]["routes_count"] == 1024
    assert ok["error"] is None and ok["latency_ms"] >= 0
    assert json.loads(bad["error"])["code"] == "invalid_args" and bad["output"] is None
    assert (outside["conversation_id"], outside["turn"]) == ("-", 0)


def test_events_cap_sets_truncated_and_keeps_total(monkeypatch):
    monkeypatch.setattr(config, "MAX_EVENTS", 2)
    r = get_events(customer_id="ACC-1007", site_id="S-1007-01", window_hours=720)
    assert r.data.truncated is True
    assert len(r.data.events) == 2 and r.data.total > 2  # newest 2 of `total`
