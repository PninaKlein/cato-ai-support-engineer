"""Offline test for the per-turn Steps view (src/steps.py) built from trace rows."""

from src import config, storage
from src.steps import table, turn_steps


def test_llm_rows_nest_under_their_node_with_fallback_reason(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "t.sqlite")
    storage.trace("c1", 1, "triage", "llm", output={"model": "openai/gpt-oss-120b", "fallback_reason": "server error (503)"},
                  latency_ms=900)
    storage.trace("c1", 1, "triage", "agent", output={"triage": {
        "product_area": "routing", "priority": "P2", "site_id": "S-1007-01", "summary": "BGP flap"},
        "site_source": "previous_turn"}, latency_ms=905)
    [node] = turn_steps("c1", 1)
    assert node["detail"] == "routing · P2 · site S-1007-01 (previous turn) · BGP flap"
    assert node["sub"][0]["detail"] == "model: openai/gpt-oss-120b (fallback: server error (503))"
    rows = table([node])
    assert rows[0]["node ms (includes sub-steps)"] == 905 and rows[1]["sub-step ms"] == 900
    assert rows[1]["step"].endswith("↳ llm: triage")
