"""Fixtures for the graph tests: a temporary database, a fake search and a fake LLM (no network)."""

import pytest

from src import approvals, config, llm, retrieval
from src.agents.state import Resolution, Triage
from src.ingestion.chunk import Chunk
from src.retrieval import SearchResult
from tests.graph.helpers import PLAYBOOK


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.sqlite")


@pytest.fixture(autouse=True)
def fake_search(monkeypatch):
    """Replace retrieval.search; set .result to control what the knowledge node gets."""
    class Fake:
        result = SearchResult(hits=[PLAYBOOK], below_threshold=False)
        queries: list[str] = []

        def __call__(self, query, k=5, rerank_query=None):
            self.queries.append((query, rerank_query))
            return self.result

    fake = Fake()
    fake.queries = []
    monkeypatch.setattr(retrieval, "search", fake)
    monkeypatch.setattr(retrieval, "document", lambda slug: [
        Chunk(chunk_id=f"{slug}#0", source="policy", slug=slug, section="s", url=f"data/policies/{slug}.md",
              text=f"{slug} text", updated=None, sha256="h")])
    monkeypatch.setattr(retrieval, "assemble", lambda finding_hits, question_hits: [
        Chunk(**h.model_dump(include={"chunk_id", "source", "slug", "section", "url", "text"}), updated=None, sha256="h")
        for h in {h.chunk_id: h for h in finding_hits + question_hits}.values()
    ])
    return fake


@pytest.fixture
def fake_llm(monkeypatch):
    """Replace llm.call; record prompts. Set fake.triage to control the triage answer."""

    class Fake:
        prompts: list[str] = []
        triage = Triage(product_area="routing", priority="P2", site_id="S-1007-01",
                        needs_scoping=False, summary="BGP flap at Austin")
        fail: set[str] = set()
        citations = ["telemetry:bgp_status"]
        resolution: dict = {}

        def __call__(self, schema, system, user, *, conversation_id, turn, step, history=None):
            self.prompts.append(system + user)
            self.histories.append(history or [])
            if step in self.fail:
                raise RuntimeError("boom")
            if schema is Triage:
                return self.triage.model_copy()
            return Resolution(**{"reply": f"reply to turn {turn}", "action": "needs_info",
                                 "citations": self.citations} | self.resolution)

    fake = Fake()
    fake.prompts = []
    fake.histories = []
    fake.resolution = {}
    monkeypatch.setattr(llm, "call", fake)
    approvals._graph.cache_clear()
    return fake
