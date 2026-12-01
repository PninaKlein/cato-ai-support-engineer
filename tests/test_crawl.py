"""Offline tests for src/ingestion/crawl.py — no network access at all."""

import datetime as dt

import httpx
import pytest

from src.ingestion.crawl import (
    FetchError,
    Fetcher,
    is_english_article_url,
    parse_front_matter,
    parse_llms_txt,
)

BASE = "https://knowledge.catonetworks.com"


# --------------------------------------------------------------------------- llms.txt


def test_parse_llms_txt_ignores_noise_keeps_order_and_dedupes():
    text = f"""# Cato Networks Knowledge Base

> Blockquote with a [link]({BASE}/docs/not-a-list-item.md) that must be ignored.

## Section A

- [Second Article]({BASE}/docs/b.md)
- [First Article]({BASE}/docs/a.md)

## Section B
- [Second Article again]({BASE}/docs/b.md)
- [Spanish]({BASE}/v1/es/docs/a.md)
"""
    assert parse_llms_txt(text) == [
        ("Second Article", f"{BASE}/docs/b.md"),
        ("First Article", f"{BASE}/docs/a.md"),
        ("Spanish", f"{BASE}/v1/es/docs/a.md"),
    ]


# --------------------------------------------------------------------------- URL filter


@pytest.mark.parametrize(
    "path, expected",
    [
        ("/docs/foo.md", True),
        ("/v1/es/docs/foo.md", False),
        ("/es/docs/foo.md", False),
        ("/docs/foo", False),
        ("/docs/sub/foo.md", False),
        ("/other/foo.md", False),
    ],
)
def test_is_english_article_url(path, expected):
    assert is_english_article_url(BASE + path) is expected


# --------------------------------------------------------------------------- front matter


def test_front_matter_normal_block_with_quoted_title_and_tags():
    text = """---
title: "Configuring Sites: IPsec \\"Phase 2\\""
slug: configuring-sites-ipsec
tags:
  - sites
  - ipsec
updated: 2025-03-14
published: 2024-01-02
canonical: https://knowledge.catonetworks.com/docs/configuring-sites-ipsec
---
# Body
"""
    fm = parse_front_matter(text)
    assert fm["title"] == 'Configuring Sites: IPsec "Phase 2"'
    assert fm["tags"] == ["sites", "ipsec"]
    assert fm["updated"] == dt.date(2025, 3, 14)
    assert fm["slug"] == "configuring-sites-ipsec"


def test_front_matter_missing_fields():
    fm = parse_front_matter("---\ntitle: Only A Title\n---\nBody text\n")
    assert fm == {"title": "Only A Title"}
    assert fm.get("updated") is None and fm.get("tags") is None


def test_no_front_matter_returns_empty_dict():
    assert parse_front_matter("# Just a heading\n\nNo front matter here.\n") == {}
    # A thematic break later in the document is not front matter.
    assert parse_front_matter("Intro\n---\ntitle: nope\n---\n") == {}


def test_empty_leading_block_is_skipped():
    # SYNTHETIC fixture: not observed on the live KB; covers the defensive branch (D5).
    text = "---\n---\n\n---\ntitle: Real Title\nupdated: 2025-01-01\n---\nBody\n"
    assert parse_front_matter(text) == {"title": "Real Title", "updated": dt.date(2025, 1, 1)}
    # Empty block with nothing after it: there is front matter, but it holds no fields.
    assert parse_front_matter("---\n---\nBody\n") == {}


# --------------------------------------------------------------------------- retries


class FakeClock:
    """Monotonic clock that only advances when sleep() is called."""

    def __init__(self):
        self.now = 0.0
        self.sleeps: list[float] = []

    def clock(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


def _fetcher(handler, fake: FakeClock) -> tuple[Fetcher, list[httpx.Request]]:
    calls: list[httpx.Request] = []

    def recording_handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return handler(len(calls))

    client = httpx.Client(transport=httpx.MockTransport(recording_handler))
    return Fetcher(client, delay_s=1.0, sleep=fake.sleep, clock=fake.clock), calls


def test_429_with_retry_after_is_honoured_then_succeeds():
    fake = FakeClock()

    def handler(n):
        if n == 1:
            return httpx.Response(429, headers={"Retry-After": "5"})
        return httpx.Response(200, text="ok")

    fetcher, calls = _fetcher(handler, fake)
    resp, attempts = fetcher.get(f"{BASE}/docs/a.md")

    assert resp.text == "ok"
    assert attempts == 2
    assert len(calls) == 2
    # Waited exactly Retry-After (not the 2s default backoff); the 1s polite delay was
    # already covered by those 5s, so no extra sleep.
    assert fake.sleeps == [5.0]


def test_404_fails_immediately_without_retry():
    fake = FakeClock()
    fetcher, calls = _fetcher(lambda n: httpx.Response(404), fake)

    with pytest.raises(FetchError) as exc:
        fetcher.get(f"{BASE}/docs/missing.md")

    assert exc.value.status == 404
    assert exc.value.attempts == 1
    assert len(calls) == 1
    assert fake.sleeps == []
