"""Telemetry tools over data/telemetry/ (synthetic CMA data).

Every tool takes the verified customer_id and only returns that customer's sites and users.
"""

import csv
import json
import math
from collections import defaultdict
from datetime import timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from src import config
from src.tools._common import (
    Args, CustomerId, Email, NoData, NotFound, SiteId, accounts, customer_site, parse_ts, sites, tool,
)

EventType = Literal["Connectivity", "Routing", "Socket", "Security", "IPsec", "Audit"]


# --------------------------------------------------------------------------- models


class Site(BaseModel):
    site_id: str
    customer_id: str
    name: str
    country: str
    connection_type: str
    socket_model: str | None
    socket_version: str | None
    ha: bool
    wan_links: list[str]
    connected_pop: str | None
    status: str
    last_seen: str | None
    native_range: str | None


class SiteList(BaseModel):
    customer_id: str
    sites: list[Site]


class Stats(BaseModel):
    avg: float
    p95: float
    max: float


class LinkSample(BaseModel):
    ts: str
    packet_loss_pct: float
    latency_ms: float
    jitter_ms: float
    upstream_mbps: float
    downstream_mbps: float


class LinkSummary(BaseModel):
    link: str
    samples: int
    outage_samples: int  # 100% packet loss
    packet_loss_pct: Stats
    latency_ms: Stats | None  # over samples that got through (loss < 100%)
    jitter_ms: Stats | None
    last: LinkSample
    worst: list[LinkSample]  # up to 5, highest loss then latency


class LinkQuality(BaseModel):
    site_id: str
    window_hours: int
    links: list[LinkSummary]


class Event(BaseModel):
    ts: str
    event_type: str
    sub_type: str
    action: str
    message: str
    link: str | None = None
    peer: str | None = None
    tunnel: str | None = None
    bgp_disconnect_error_code: str | None = None
    direction: str | None = None
    src: str | None = None
    dst: str | None = None
    signature_id: str | int | None = None
    verdict: str | None = None


class EventList(BaseModel):
    site_id: str
    window_hours: int
    event_type: str | None
    total: int
    truncated: bool
    events: list[Event]  # newest first


# Status and client files differ per scenario: shared fields are typed, scenario-specific
# fields (e.g. static_ranges_overriding, psk_last_changed) pass through as extra fields.
_EVIDENCE = ConfigDict(extra="allow")


class BgpNeighbor(BaseModel):
    model_config = _EVIDENCE
    peer_ip: str
    peer_asn: int
    cato_asn: int
    state: str
    routes_count: int
    routes_limit: int
    flaps_24h: int
    hold_time_configured: int
    keepalive_configured: int
    hold_time_negotiated: int | None = None
    uptime_seconds: int | None = None
    last_error: str | None = None


class BgpStatus(BaseModel):
    site_id: str
    queried_at: str
    neighbors: list[BgpNeighbor]


class Tunnel(BaseModel):
    model_config = _EVIDENCE
    status: str
    last_error: str | None = None


class IpsecStatus(BaseModel):
    model_config = _EVIDENCE
    site_id: str
    queried_at: str
    peer: str
    ike_version: str
    initiator: str
    primary: Tunnel
    secondary: Tunnel | None = None
    note: str | None = None


class ClientDiagnostics(BaseModel):
    model_config = _EVIDENCE
    user_email: str
    customer_id: str
    queried_at: str
    os: str
    client_version: str
    last_connect_attempt: str | None = None
    last_error: str | None = None
    network: dict


# --------------------------------------------------------------------------- args


class CustomerArgs(Args):
    customer_id: CustomerId


class SiteArgs(Args):
    customer_id: CustomerId
    site_id: SiteId


class LinkQualityArgs(SiteArgs):
    window_hours: int = Field(24, ge=1, le=24)


class EventsArgs(SiteArgs):
    event_type: EventType | None = None
    window_hours: int = Field(24, ge=1, le=720)


class ClientArgs(Args):
    customer_id: CustomerId
    user_email: Email


# --------------------------------------------------------------------------- helpers


def _site_file(folder: str, site_id: str, suffix: str):
    path = config.TELEMETRY_DIR / folder / f"{site_id}{suffix}"
    if not path.is_file():
        raise NoData(f"no {folder} data for site {site_id}")
    return path


def _in_window(ts: str, hours: int) -> bool:
    t = parse_ts(ts)
    return config.NOW - timedelta(hours=hours) <= t <= config.NOW


def _stats(values: list[float]) -> Stats | None:
    if not values:
        return None
    ordered = sorted(values)
    p95 = ordered[max(0, math.ceil(0.95 * len(ordered)) - 1)]  # nearest rank
    return Stats(avg=round(sum(values) / len(values), 2), p95=p95, max=ordered[-1])


def _summarise(link: str, rows: list[LinkSample]) -> LinkSummary:
    through = [r for r in rows if r.packet_loss_pct < 100]
    return LinkSummary(
        link=link,
        samples=len(rows),
        outage_samples=len(rows) - len(through),
        packet_loss_pct=_stats([r.packet_loss_pct for r in rows]),
        latency_ms=_stats([r.latency_ms for r in through]),
        jitter_ms=_stats([r.jitter_ms for r in through]),
        last=rows[-1],
        worst=sorted(rows, key=lambda r: (r.packet_loss_pct, r.latency_ms), reverse=True)[:5],
    )


# --------------------------------------------------------------------------- tools


@tool(CustomerArgs, source="telemetry:sites")
def list_sites(args: CustomerArgs) -> SiteList:
    if args.customer_id not in accounts():
        raise NotFound(f"no account {args.customer_id}")
    own = [Site(**s) for s in sites().values() if s["customer_id"] == args.customer_id]
    return SiteList(customer_id=args.customer_id, sites=own)


@tool(SiteArgs, source="telemetry:sites")
def get_site_status(args: SiteArgs) -> Site:
    return Site(**customer_site(args.customer_id, args.site_id))


@tool(LinkQualityArgs, source="telemetry:link_quality")
def get_link_quality(args: LinkQualityArgs) -> LinkQuality:
    customer_site(args.customer_id, args.site_id)
    path = _site_file("link_quality", args.site_id, ".csv")
    by_link: dict[str, list[LinkSample]] = defaultdict(list)
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if _in_window(row["ts"], args.window_hours):
                by_link[row.pop("link")].append(LinkSample(**row))
    if not by_link:
        raise NoData(f"no link samples in the last {args.window_hours}h for site {args.site_id}")
    links = [_summarise(link, sorted(rows, key=lambda r: r.ts)) for link, rows in sorted(by_link.items())]
    return LinkQuality(site_id=args.site_id, window_hours=args.window_hours, links=links)


@tool(EventsArgs, source="telemetry:events")
def get_events(args: EventsArgs) -> EventList:
    customer_site(args.customer_id, args.site_id)
    path = _site_file("events", args.site_id, ".jsonl")
    with path.open(encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    matches = [
        Event(**{k: v for k, v in r.items() if k != "site_id"})
        for r in rows
        if _in_window(r["ts"], args.window_hours)
        and (args.event_type is None or r["event_type"] == args.event_type)
    ]
    matches.sort(key=lambda e: e.ts, reverse=True)
    return EventList(
        site_id=args.site_id,
        window_hours=args.window_hours,
        event_type=args.event_type,
        total=len(matches),
        truncated=len(matches) > config.MAX_EVENTS,
        events=matches[: config.MAX_EVENTS],
    )


@tool(SiteArgs, source="telemetry:bgp_status")
def get_bgp_status(args: SiteArgs) -> BgpStatus:
    customer_site(args.customer_id, args.site_id)
    return BgpStatus(**json.loads(_site_file("bgp_status", args.site_id, ".json").read_text("utf-8")))


@tool(SiteArgs, source="telemetry:ipsec_status")
def get_ipsec_status(args: SiteArgs) -> IpsecStatus:
    customer_site(args.customer_id, args.site_id)
    return IpsecStatus(**json.loads(_site_file("ipsec_status", args.site_id, ".json").read_text("utf-8")))


@tool(ClientArgs, source="telemetry:clients")
def get_client_diagnostics(args: ClientArgs) -> ClientDiagnostics:
    path = config.TELEMETRY_DIR / "clients" / f"{args.user_email}.json"
    data = json.loads(path.read_text("utf-8")) if path.is_file() else None
    if args.customer_id not in accounts() or data is None or data.get("customer_id") != args.customer_id:
        raise NotFound(f"no client diagnostics for {args.user_email} in customer {args.customer_id}")
    return ClientDiagnostics(**data)
