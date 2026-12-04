"""Offline tests for chunking and hybrid search (fake embedder and reranker, no model downloads)."""

import hashlib
import json
import re

import numpy as np
import pytest
from qdrant_client import QdrantClient, models

from src import config, retrieval, storage
from src.ingestion import chunk
from src.ingestion.chunk import chunk_document

INDEX_BLOCK = (
    "> ## Documentation Index\n> Fetch the complete documentation index at: https://x/llms.txt\n"
    "> Use this file to discover all available pages before exploring further.\n"
)
WORDS = " ".join(f"word{i}" for i in range(60))  # ~100 tokens: above the merge limit


def _doc(body, **kw):
    args = dict(source="kb", slug="s", title="Title", url="https://x/s", updated=None, body=body) | kw
    return chunk_document(**args)


def test_strips_index_block_and_images():
    [c] = _doc(f"{INDEX_BLOCK}\n# Title\n\nIntro {WORDS} ![](https://cdn/x.png) [![](https://cdn/y.png)](https://cdn/y)")
    assert "Documentation Index" not in c.text and "cdn" not in c.text and "Intro" in c.text


def test_splits_on_h2_h3_with_title_prefix():
    chunks = _doc(f"# Title\n\n## Setup\n{WORDS}\n\n### Step 1\n{WORDS}\n\n#### Detail\n{WORDS}")
    assert [c.section for c in chunks] == ["Setup", "Step 1"]
    assert chunks[0].text.startswith("Title > Setup\n\n") and "#### Detail" in chunks[1].text
    assert [c.chunk_id for c in chunks] == ["s#0", "s#1"]


def test_headings_inside_code_fences_are_not_split():
    chunks = _doc(f"## Setup\n{WORDS}\n```\n## not a heading\n```")
    assert len(chunks) == 1 and "## not a heading" in chunks[0].text


def test_small_sections_merge_into_the_next():
    chunks = _doc(f"## Overview\nShort.\n\n## Symptoms\n{WORDS}\n\n## Tail\nTiny.")
    assert [c.section for c in chunks] == ["Overview"]
    assert "Short." in chunks[0].text and "Symptoms" in chunks[0].text and "Tiny." in chunks[0].text


def test_large_sections_split_on_paragraphs():
    body = "## Big\n" + "\n\n".join(WORDS for _ in range(10))  # ~1000 tokens
    chunks = _doc(body)
    assert len(chunks) > 1 and all(c.section == "Big" for c in chunks)
    assert all(chunk.tokens(c.text) <= chunk.MAX_TOKENS + 20 for c in chunks)


def test_policies_use_their_id_as_slug():
    chunks = chunk.chunk_policy(config.DATA_DIR / "sla_policy.md", "POL-SLA")
    assert chunks and {(c.source, c.slug) for c in chunks} == {("policy", "POL-SLA")}
    assert chunks[0].url == "data/sla_policy.md"


# --- search on a tiny in-memory collection ---

def _bag(text: str, dims: int = 64) -> dict[int, float]:
    out: dict[int, float] = {}
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        i = int(hashlib.md5(w.encode()).hexdigest(), 16) % dims
        out[i] = out.get(i, 0.0) + 1.0
    return out


def _dense(text):
    v = np.zeros(64)
    for i, x in _bag(text).items():
        v[i] = x
    return v / (np.linalg.norm(v) or 1)


def _sparse(text):
    b = _bag(text, 10_000)
    return models.SparseVector(indices=list(b), values=list(b.values()))


DOCS = [
    ("bgp", "kb", "BGP neighbors > Timers\n\nhold timer keepalive bgp neighbor socket"),
    ("mtu", "kb", "MTU > DTLS\n\nmtu dtls tunnel fragmentation df bit"),
    ("POL-SEV1", "policy", "Sev-1 > Definition\n\nsev1 outage escalation page"),
]
LONG = [f"Long > Part {i}\n\nlongdoc part{i} " + WORDS * 3 for i in range(5)]  # ~300 tokens each


@pytest.fixture
def index(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "t.sqlite")
    monkeypatch.setattr(retrieval, "embed_query", lambda q: _dense(q).tolist())
    monkeypatch.setattr(retrieval, "sparse_query", _sparse)
    monkeypatch.setattr(retrieval, "sparse_docs", lambda texts: [_sparse(t) for t in texts])
    monkeypatch.setattr(retrieval, "rerank", lambda q, texts: [float(len(set(q.split()) & set(t.split()))) for t in texts])
    chunks = [
        chunk.Chunk(chunk_id=f"{s}#0", source=src, slug=s, section="x", url="u", updated=None, sha256="h", text=t)
        for s, src, t in DOCS
    ] + [
        chunk.Chunk(chunk_id=f"long#{i}", source="kb", slug="long", section=f"Part {i}", url="u", updated=None,
                    sha256="h", text=t)
        for i, t in enumerate(LONG)
    ]
    client = QdrantClient(":memory:")
    retrieval.load_collection(client, chunks, np.array([_dense(c.text) for c in chunks]), stamp="test")
    monkeypatch.setattr(retrieval, "_client", lambda: client)


def test_search_returns_best_chunk_first(index):
    r = retrieval.search("bgp hold timer keepalive", k=2)
    assert [h.slug for h in r.hits][0] == "bgp" and len(r.hits) == 2
    assert r.hits[0].rerank_score >= r.hits[1].rerank_score and r.hits[0].fused_score > 0


def test_rerank_query_replaces_query_for_reranking(index):
    r = retrieval.search("bgp hold timer keepalive mtu dtls", rerank_query="mtu dtls tunnel")
    assert r.hits[0].slug == "mtu"


def test_source_filter(index):
    r = retrieval.search("sev1 outage bgp", source="policy")
    assert {h.source for h in r.hits} == {"policy"}


def test_below_threshold(index, monkeypatch):
    monkeypatch.setattr(config, "RETRIEVAL_THRESHOLD", 1.5)
    assert retrieval.search("bgp hold").below_threshold is False  # 2 overlapping words
    assert retrieval.search("bgp").below_threshold is True


def test_search_writes_retrieval_trace(index):
    retrieval.search("mtu dtls")
    conn = storage.connect()
    try:
        step, kind, output = conn.execute("SELECT step, kind, output FROM traces").fetchone()
    finally:
        conn.close()
    out = json.loads(output)
    assert (step, kind) == ("search", "retrieval") and out["hits"][0]["slug"] == "mtu" and "text" not in out["hits"][0]


def _hit(chunk_id, text):
    slug = chunk_id.split("#")[0]
    return retrieval.Hit(chunk_id=chunk_id, source="kb", slug=slug, section="x", url="u", text=text,
                         fused_score=0.0, rerank_score=0.0)


BGP, MTU = _hit("bgp#0", DOCS[0][2]), _hit("mtu#0", DOCS[1][2])


def test_assemble_findings_first_then_question_hits_top_one_expanded(index, monkeypatch):
    monkeypatch.setattr(config, "KB_ARTICLE_TOKENS", 700)  # long#1 + long#2 fit, long#3 doesn't
    out = retrieval.assemble([BGP], [_hit("long#1", LONG[1]), MTU])
    assert [c.chunk_id for c in out] == ["bgp#0", "long#1", "long#2", "mtu#0"]


def test_assemble_respects_the_budget_and_dedupes(index, monkeypatch):
    monkeypatch.setattr(config, "KB_CONTEXT_TOKENS", 400)  # room for long#1 but not long#2
    out = retrieval.assemble([BGP], [_hit("long#1", LONG[1]), BGP, MTU])
    assert [c.chunk_id for c in out] == ["bgp#0", "long#1", "mtu#0"]


def test_refuses_index_built_with_another_model(tmp_path, monkeypatch):
    (tmp_path / "manifest.json").write_text(json.dumps({"embed_model": "other/model"}))
    monkeypatch.setattr(config, "INDEX_DIR", tmp_path)
    retrieval._client.cache_clear()
    with pytest.raises(RuntimeError, match="rebuild the index"):
        retrieval._client()
