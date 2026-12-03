"""Heading-aware chunking of the KB snapshot and the internal policies (ADR-005)."""

import hashlib
import re
from pathlib import Path

import yaml
from pydantic import BaseModel

from src import config

MIN_TOKENS, MAX_TOKENS = 50, 400
_INDEX_BLOCK = re.compile(r"^> ## Documentation Index\n(?:>.*\n?)*", re.M)
_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_EMPTY_LINK = re.compile(r"\[\]\([^)]*\)")  # left over from a linked image
_HEADING = re.compile(r"^(#{1,3}) +(.+?)\s*#*\s*$")


class Chunk(BaseModel):
    chunk_id: str
    source: str  # kb | policy
    slug: str  # KB slug or policy id (POL-*): the citation id evals compare against
    section: str
    url: str
    updated: str | None
    sha256: str
    text: str  # "title > section" prefix + section text


def tokens(text: str) -> int:
    return len(text) // 4  # rough estimate, no tokenizer needed


def clean(body: str) -> str:
    body = _INDEX_BLOCK.sub("", body)
    return _EMPTY_LINK.sub("", _IMAGE.sub("", body))


def sections(title: str, body: str) -> list[tuple[str, str]]:
    """Split on H2/H3 outside code fences. Text before the first H2 is named after the title."""
    out, name, buf, fence = [], title, [], False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        m = None if fence else _HEADING.match(line)
        if m and len(m[1]) == 1:
            continue  # the H1 repeats the title
        if m:
            out.append((name, "\n".join(buf).strip()))
            name, buf = m[2], []
        else:
            buf.append(line)
    out.append((name, "\n".join(buf).strip()))
    return [(n, t) for n, t in out if t]


def _merge_small(secs: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Merge sections under MIN_TOKENS into the next one (the last into the previous)."""
    out, carry = [], None
    for name, text in secs:
        if carry:
            name, text = carry[0], f"{carry[1]}\n\n{name}\n{text}"
            carry = None
        if tokens(text) < MIN_TOKENS:
            carry = (name, text)
        else:
            out.append((name, text))
    if carry:
        if out:
            out[-1] = (out[-1][0], f"{out[-1][1]}\n\n{carry[0]}\n{carry[1]}")
        else:
            out.append(carry)
    return out


def _split_large(text: str) -> list[str]:
    """Pack paragraphs (lines, for a huge paragraph) into parts of at most ~MAX_TOKENS."""
    units = []
    for para in re.split(r"\n\s*\n", text):
        units += para.splitlines() if tokens(para) > MAX_TOKENS else [para]
    parts, cur = [], ""
    for u in units:
        if cur and tokens(cur) + tokens(u) > MAX_TOKENS:
            parts.append(cur)
            cur = ""
        cur = f"{cur}\n\n{u}" if cur else u
    return parts + [cur] if cur else parts


def chunk_document(*, source: str, slug: str, title: str, url: str, updated: str | None, body: str) -> list[Chunk]:
    chunks = []
    for section, text in _merge_small(sections(title, clean(body))):
        prefix = title if section == title else f"{title} > {section}"
        for part in _split_large(text):
            full = f"{prefix}\n\n{part}"
            chunks.append(Chunk(
                chunk_id=f"{slug}#{len(chunks)}", source=source, slug=slug, section=section, url=url,
                updated=updated, sha256=hashlib.sha256(full.encode()).hexdigest(), text=full,
            ))
    return chunks


def chunk_article(path: Path) -> list[Chunk]:
    _, front, body = path.read_text(encoding="utf-8").split("---\n", 2)
    meta = yaml.safe_load(front)
    updated = meta.get("updated")
    return chunk_document(
        source="kb", slug=meta["slug"], title=meta["title"], url=f"https://{meta['canonical']}",
        updated=updated.isoformat() if hasattr(updated, "isoformat") else updated, body=body,
    )


def chunk_policy(path: Path, policy_id: str) -> list[Chunk]:
    body = path.read_text(encoding="utf-8")
    title = re.search(r"^# +(.+)$", body, re.M)[1]
    url = path.relative_to(config.ROOT).as_posix()
    return chunk_document(source="policy", slug=policy_id, title=title, url=url, updated=None, body=body)


def all_chunks() -> list[Chunk]:
    chunks = []
    for path in sorted((config.KB_SNAPSHOT_DIR / "articles").glob("*.md")):
        chunks += chunk_article(path)
    for path in sorted((config.DATA_DIR / "policies").glob("POL-*.md")):
        chunks += chunk_policy(path, path.stem)
    chunks += chunk_policy(config.DATA_DIR / "sla_policy.md", "POL-SLA")
    return chunks
