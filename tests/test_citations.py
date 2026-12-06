"""Display of citations: numbered markers in the reply and the numbered source list (src/citations.py)."""

from src.agents.state import SourceRef
from src.citations import anchor, entries, escape, render

KB = "https://knowledge.catonetworks.com/xops-network-playbook-bgp-prefix-exhaustion"
REFS = {
    "xops-network-playbook-bgp-prefix-exhaustion": SourceRef(
        url=KB, title="XOps Network Playbook - BGP Prefix Exhaustion", sections=["Check BGP Status", "Symptoms"]),
    "POL-CREDIT": SourceRef(url="data/policies/POL-CREDIT.md", title="POL-CREDIT: SLA credits", sections=["Process"]),
}
CITES = ["telemetry:bgp_status", "xops-network-playbook-bgp-prefix-exhaustion", "POL-CREDIT"]


def test_anchor_matches_the_kb_heading_ids():
    assert anchor("Advanced BGP Settings") == "advanced-bgp-settings"
    assert anchor("(Optional) Step 2 - Review Ping & Traceroute data") == "optional-step-2-review-ping-traceroute-data"


def test_entries_number_sources_with_titles_and_section_links():
    items = entries(CITES, REFS)
    assert [(e["n"], e["kind"]) for e in items] == [(1, "telemetry"), (2, "kb"), (3, "policy")]
    assert items[0]["label"] == "BGP status (telemetry)" and items[0]["url"] is None
    assert items[1]["label"] == "XOps Network Playbook - BGP Prefix Exhaustion › Check BGP Status"
    assert items[1]["url"] == KB + "#check-bgp-status"
    assert items[2]["path"] == "data/policies/POL-CREDIT.md" and items[2]["url"] is None


def test_render_replaces_citation_groups_with_numbered_markers():
    items = entries(CITES, REFS)
    out = render("Limit reached (telemetry:bgp_status, xops-network-playbook-bgp-prefix-exhaustion). "
                 "Per [POL-CREDIT] no amount yet.", items)
    assert out == (f"Limit reached \\[1\\][\\[2\\]]({KB}#check-bgp-status). Per \\[3\\] no amount yet.")


def test_render_leaves_ordinary_brackets_and_drops_uncited_ids():
    assert render("A banking app (e.g., a pinned one) fails (P2).", []) == "A banking app (e.g., a pinned one) fails (P2)."
    assert render("See (made-up-article-here).", []) == "See."  # an id the guardrail dropped
    one = entries(["POL-CREDIT"], REFS)
    assert render("Twice (POL-CREDIT; POL-CREDIT).", one) == "Twice \\[1\\]."


def test_bare_ids_become_markers_too():
    items = entries(CITES, REFS)
    out = render("Within 2 business days per POL-CREDIT. Limit reached xops-network-playbook-bgp-prefix-exhaustion. "
                 "See telemetry:bgp_status.", items)
    assert out == (f"Within 2 business days per \\[3\\]. Limit reached [\\[2\\]]({KB}#check-bgp-status). See \\[1\\].")


def test_sources_the_text_never_mentions_get_markers_at_the_end():
    items = entries(CITES, REFS)
    out = render("The route limit is reached [xops-network-playbook-bgp-prefix-exhaustion].", items)
    assert out == f"The route limit is reached [\\[2\\]]({KB}#check-bgp-status). \\[1\\]\\[3\\]"


def test_dollar_signs_stay_money():
    assert escape("$3,600 of $18,000") == "\\$3,600 of \\$18,000"
    assert "\\$3,600" in render("We can't confirm $3,600 [POL-CREDIT].", entries(CITES, REFS))
