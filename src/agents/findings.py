"""Rule-based facts read off telemetry and ticket history (no LLM). Findings steer the KB search (ADR-006) and are
quoted in replies; history lists earlier tickets for the site and drives the repeat-contact rule (ADR-010)."""

from collections import defaultdict
from datetime import timedelta

from src import config
from src.agents.state import Evidence


def findings(evidence: list[Evidence]) -> list[str]:
    """Plain facts read off the telemetry by rule (no LLM), used to steer the KB search."""
    out = []
    for e in (e for e in evidence if e.ok and e.data):
        if e.tool == "get_events":
            events = e.data["events"]
            site = e.data["site_id"]
            drops = sorted(x["ts"] for x in events if x["sub_type"] == "Disconnected")
            if drops:
                out.append(f"{len(drops)} disconnects between {drops[0]} and {drops[-1]} at site {site}")
            out += [f"Last-mile quality alert at site {site}: {x['message']}"
                    for x in events if x["sub_type"] == "Last-Mile Quality"]
            blocks = defaultdict(list)
            for x in events:
                if x["event_type"] == "Security" and x["action"] == "Block":
                    blocks[(x["sub_type"], x.get("verdict"), x.get("src"), x.get("dst"))].append(x["ts"])
            out += [f"{len(ts)} {sub} blocks (verdict {verdict}) from {src} to {dst} at site {site}; "
                    f"events at {', '.join(sorted(ts))}" for (sub, verdict, src, dst), ts in blocks.items()]
        elif e.tool == "get_link_quality":
            for link in e.data["links"]:
                loss, jitter = link["packet_loss_pct"], link["jitter_ms"]
                if loss["avg"] >= 1 or link["outage_samples"]:
                    out.append(f"{link['link']} packet loss avg {loss['avg']}% (max {loss['max']}%), "
                               f"{link['outage_samples']} outage samples, jitter p95 {jitter['p95']} ms "
                               f"over {e.data['window_hours']}h at site {e.data['site_id']}")
        if e.tool == "get_bgp_status":
            for n in e.data["neighbors"]:
                if n["state"] != "Established":
                    out.append(f"BGP neighbor {n['peer_ip']} is {n['state']}")
                if n["routes_count"] >= n["routes_limit"]:
                    out.append(f"BGP route limit reached: routes_count {n['routes_count']}/{n['routes_limit']}")
                if n["flaps_24h"]:
                    out.append(f"BGP session flapped {n['flaps_24h']} times in 24h, last error {n['last_error']}")
        elif e.tool == "get_client_diagnostics" and e.data.get("last_error"):
            net = e.data.get("network") or {}
            facts = (["captive portal detected"] * bool(net.get("captive_portal_detected"))
                     + [f"{p.upper().replace('_', ' ')} unreachable" for p in ("udp_443", "tcp_443")
                        if net.get(f"{p}_reachable") is False])
            out.append(f"Cato Client error {e.data['last_error']}"
                       + (f" on network {net['ssid']}" if net.get("ssid") else "")
                       + (f": {', '.join(facts)}" if facts else ""))
        elif e.tool == "get_ipsec_status":
            for name in ("primary", "secondary"):
                t = e.data.get(name)
                if t and t["status"] != "up":
                    out.append(f"IPsec {name} tunnel {t['status']}, last error {t['last_error']}")
    return out


def earlier_tickets(evidence: list[Evidence], site_id: str | None, days: int | None = None,
                     area: str | None = None) -> list[dict]:
    e = next((e for e in evidence if e.tool == "get_ticket_history" and e.ok and e.data), None)
    since = (config.NOW - timedelta(days=days)).isoformat().replace("+00:00", "Z") if days else ""
    return [t for t in e.data["tickets"] if t["site_id"] == site_id and t["created_at"] >= since
            and (area is None or t["product_area"] == area)] if e and site_id else []


def ticket_history(evidence: list[Evidence], site_id: str | None) -> list[str]:
    """Earlier tickets for the resolved site, by rule."""
    earlier = earlier_tickets(evidence, site_id)
    if not earlier:
        return []
    listed = ", ".join(f"{t['ticket_id']} ({t['created_at'][:10]}, {t['status']}: {t['subject']})" for t in earlier)
    return [f"{len(earlier)} earlier tickets for this site: {listed}"]
