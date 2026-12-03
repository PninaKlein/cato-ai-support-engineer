"""Build index/ (chunks, dense embeddings, manifest) from kb_snapshot/ and the policies (ADR-006).

Run: python -m src.ingestion.build_index
"""

import hashlib
import json
import time
from datetime import datetime, timezone

import numpy as np
from fastembed import TextEmbedding

from src import config
from src.ingestion.chunk import all_chunks


def main() -> None:
    start = time.monotonic()
    chunks = all_chunks()
    print(f"{len(chunks)} chunks; embedding with {config.EMBED_MODEL} ...")
    embedder = TextEmbedding(config.EMBED_MODEL, cache_dir=str(config.MODELS_DIR))
    # Embed shortest first so each batch pads to similar lengths; vectors stay in chunk order.
    order = sorted(range(len(chunks)), key=lambda i: len(chunks[i].text))
    embedded = [None] * len(chunks)
    for n in range(0, len(order), 1000):
        ids = order[n:n + 1000]
        for i, v in zip(ids, embedder.embed([chunks[i].text for i in ids], batch_size=64)):
            embedded[i] = v
        print(f"  {n + len(ids)}/{len(chunks)} embedded ({time.monotonic() - start:.0f}s)")
    vectors = np.array(embedded, dtype=np.float16)

    out = config.INDEX_DIR
    out.mkdir(exist_ok=True)
    with open(out / "chunks.jsonl", "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(c.model_dump_json() + "\n")
    np.save(out / "embeddings.npy", vectors)
    manifest = {
        "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "kb_manifest_sha256": hashlib.sha256((config.KB_SNAPSHOT_DIR / "manifest.json").read_bytes()).hexdigest(),
        "embed_model": config.EMBED_MODEL,
        "sparse_model": config.SPARSE_MODEL,
        "rerank_model": config.RERANK_MODEL,
        "dims": int(vectors.shape[1]),
        "chunks": len(chunks),
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"done in {time.monotonic() - start:.0f}s -> {out}")


if __name__ == "__main__":
    main()
