"""Hybrid KB search (ADR-006): dense + BM25 in Qdrant, RRF fusion, cross-encoder rerank."""

import atexit
import functools
import hashlib
import json
import time

import numpy as np
from pydantic import BaseModel
from qdrant_client import QdrantClient, models

from src import config, storage
from src.ingestion.chunk import Chunk, tokens
from src.tools import trace_context

COLLECTION = "kb"


class Hit(BaseModel):
    chunk_id: str
    source: str
    slug: str  # citation id: KB slug or POL-*
    section: str
    url: str
    text: str
    fused_score: float
    rerank_score: float


class SearchResult(BaseModel):
    hits: list[Hit]
    below_threshold: bool


# Models (fastembed, loaded on first use). Tests replace these four functions.
@functools.cache
def _model(kind: str):
    from fastembed import SparseTextEmbedding, TextEmbedding
    from fastembed.rerank.cross_encoder import TextCrossEncoder

    cls, name = {
        "dense": (TextEmbedding, config.EMBED_MODEL),
        "sparse": (SparseTextEmbedding, config.SPARSE_MODEL),
        "rerank": (TextCrossEncoder, config.RERANK_MODEL),
    }[kind]
    return cls(name, cache_dir=str(config.MODELS_DIR))


def embed_query(query: str) -> list[float]:
    return next(_model("dense").query_embed(query)).tolist()


def _sparse(e) -> models.SparseVector:
    return models.SparseVector(indices=e.indices.tolist(), values=e.values.tolist())


def sparse_query(query: str) -> models.SparseVector:
    return _sparse(next(_model("sparse").query_embed(query)))


def sparse_docs(texts: list[str]) -> list[models.SparseVector]:
    return [_sparse(e) for e in _model("sparse").embed(texts, batch_size=256)]


def rerank(query: str, texts: list[str]) -> list[float]:
    return [float(s) for s in _model("rerank").rerank(query, texts)]


def load_collection(client: QdrantClient, chunks: list[Chunk], embeddings: np.ndarray, stamp: str) -> None:
    """(Re)create the collection from the committed index."""
    if client.collection_exists(COLLECTION):
        client.delete_collection(COLLECTION)
    client.create_collection(
        COLLECTION,
        vectors_config={"dense": models.VectorParams(size=embeddings.shape[1], distance=models.Distance.COSINE)},
        sparse_vectors_config={"bm25": models.SparseVectorParams(modifier=models.Modifier.IDF)},
        metadata={"index_sha256": stamp},
    )
    if config.QDRANT_URL:  # embedded mode has no payload indexes
        client.create_payload_index(COLLECTION, "source", models.PayloadSchemaType.KEYWORD)
    sparse = sparse_docs([c.text for c in chunks])
    for i in range(0, len(chunks), 256):
        client.upsert(COLLECTION, [
            models.PointStruct(
                id=j, vector={"dense": embeddings[j].astype(np.float32).tolist(), "bm25": sparse[j]},
                payload=chunks[j].model_dump(),
            )
            for j in range(i, min(i + 256, len(chunks)))
        ])


@functools.cache
def _client() -> QdrantClient:
    manifest_bytes = (config.INDEX_DIR / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    if manifest["embed_model"] != config.EMBED_MODEL:
        raise RuntimeError(
            f"index/ was built with {manifest['embed_model']} but EMBED_MODEL is {config.EMBED_MODEL}: "
            "rebuild the index (python -m src.ingestion.build_index)"
        )
    client = QdrantClient(url=config.QDRANT_URL) if config.QDRANT_URL else QdrantClient(path=str(config.QDRANT_PATH))
    atexit.register(client.close)  # embedded Qdrant errors if left to close at interpreter shutdown
    stamp = hashlib.sha256(manifest_bytes).hexdigest()
    current = client.get_collection(COLLECTION).config.metadata if client.collection_exists(COLLECTION) else None
    if (current or {}).get("index_sha256") != stamp:
        lines = (config.INDEX_DIR / "chunks.jsonl").read_text(encoding="utf-8").splitlines()
        chunks = [Chunk.model_validate_json(line) for line in lines]
        load_collection(client, chunks, np.load(config.INDEX_DIR / "embeddings.npy"), stamp)
    return client


def _index(chunk_id: str) -> int:
    return int(chunk_id.rsplit("#", 1)[1])


def _article(slug: str) -> list[Chunk]:
    flt = models.Filter(must=[models.FieldCondition(key="slug", match=models.MatchValue(value=slug))])
    points, _ = _client().scroll(COLLECTION, scroll_filter=flt, limit=10_000)
    return sorted((Chunk.model_validate(p.payload) for p in points), key=lambda c: _index(c.chunk_id))


def document(slug: str) -> list[Chunk]:
    """All chunks of one article or policy, in order (e.g. POL-SEC)."""
    return _article(slug)


def _expand(hit: Hit) -> list[Chunk]:
    """The hit's article whole if it fits KB_ARTICLE_TOKENS, else the hit and what follows up to that cap."""
    article = _article(hit.slug)
    if sum(tokens(c.text) for c in article) > config.KB_ARTICLE_TOKENS:
        article = [c for c in article if _index(c.chunk_id) >= _index(hit.chunk_id)]
    out, used = [], 0
    for c in article:
        if used + tokens(c.text) > config.KB_ARTICLE_TOKENS:
            break
        out.append(c)
        used += tokens(c.text)
    return out


def _as_chunk(h: Hit) -> Chunk:
    return Chunk(chunk_id=h.chunk_id, source=h.source, slug=h.slug, section=h.section, url=h.url,
                 updated=None, sha256="", text=h.text)


def assemble(finding_hits: list[Hit], question_hits: list[Hit]) -> list[Chunk]:
    """KB context for resolution (ADR-006): each finding's top article first, expanded; then the
    question's hits as single chunks (the top one expanded), up to KB_CONTEXT_TOKENS. Deduped by
    chunk_id; grouped by article in order of first use, in document order."""
    picked: dict[str, Chunk] = {}
    used = 0
    candidates = [c for h in finding_hits for c in _expand(h)]
    for i, h in enumerate(question_hits):
        candidates += _expand(h) if i == 0 else [_as_chunk(h)]
    for c in candidates:
        if c.chunk_id not in picked and used + tokens(c.text) <= config.KB_CONTEXT_TOKENS:
            picked[c.chunk_id] = c
            used += tokens(c.text)
    slugs = list(dict.fromkeys(c.slug for c in picked.values()))
    return sorted(picked.values(), key=lambda c: (slugs.index(c.slug), _index(c.chunk_id)))


def search(query: str, k: int = 5, source: str | None = None, rerank_query: str | None = None) -> SearchResult:
    """Dense top 20 + BM25 top 20, RRF, rerank, keep k. One `retrieval` trace row.

    rerank_query: a short query for the cross-encoder when `query` is a long message.
    """
    start = time.monotonic()
    flt = models.Filter(must=[models.FieldCondition(key="source", match=models.MatchValue(value=source))]) if source else None
    points = _client().query_points(
        COLLECTION,
        prefetch=[
            models.Prefetch(query=embed_query(query), using="dense", limit=config.PREFETCH_K, filter=flt),
            models.Prefetch(query=sparse_query(query), using="bm25", limit=config.PREFETCH_K, filter=flt),
        ],
        query=models.RrfQuery(rrf=models.Rrf(k=config.RRF_K)),
        limit=config.PREFETCH_K,
        with_payload=True,
    ).points
    scores = rerank(rerank_query or query, [p.payload["text"] for p in points]) if points else []
    ranked = sorted(zip(points, scores), key=lambda ps: ps[1], reverse=True)[:k]
    hits = [
        Hit(**{f: p.payload[f] for f in ("chunk_id", "source", "slug", "section", "url", "text")},
            fused_score=p.score, rerank_score=s)
        for p, s in ranked
    ]
    result = SearchResult(hits=hits, below_threshold=not hits or hits[0].rerank_score < config.RETRIEVAL_THRESHOLD)
    conversation_id, turn = trace_context.get()
    storage.trace(
        conversation_id, turn, "search", "retrieval", input={"query": query, "rerank_query": rerank_query, "k": k, "source": source},
        output={
            "below_threshold": result.below_threshold,
            "hits": [h.model_dump(exclude={"text"}) for h in hits],
        },
        latency_ms=round((time.monotonic() - start) * 1000),
    )
    return result
