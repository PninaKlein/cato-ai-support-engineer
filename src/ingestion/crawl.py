"""Polite, resumable crawler for Cato's public knowledge base.

Run:  python -m src.ingestion.crawl [--limit N] [--out DIR]

Discovers English articles from https://knowledge.catonetworks.com/llms.txt, fetches each
raw Markdown file sequentially, stores it byte-for-byte under <out>/articles/<slug>.md and
writes <out>/manifest.json. Failures are appended to <out>/failures.jsonl.

The User-Agent is "CatoHomeTaskKBCrawler/1.0 (+mailto:<contact>)". <contact> comes from
the KB_CRAWLER_CONTACT environment variable (or the same key in the gitignored .env), so no
personal address is committed. The crawl refuses to start without it.

Design notes (approved decisions; referenced as D1..D8)
-------------------------------------------------------
D1  Slug = the URL filename stem (/docs/<slug>.md), not the front-matter `slug`. Resume
    needs a filename known *before* downloading. The `[^/]+` path filter makes path
    traversal impossible.
D2  Host check: besides the path regex, the URL host must be knowledge.catonetworks.com,
    so an off-site link in llms.txt is never followed.
D3  Atomic writes: articles (and the manifest) are written to `<name>.tmp` and then
    os.replace()d into place. A crash mid-write never leaves a truncated file that a
    resume would mistake for a complete one.
D4  Title fallback: if the front matter has no `title`, use the llms.txt link text.
    YAML dates/datetimes in `updated`/`published` are serialised as ISO strings.
D5  "Empty leading block": if a file starts with an empty `---`/`---` block, skip it and
    parse the real block right after it (if there is one). A non-dict YAML result -> {}.
    A UTF-8 BOM is stripped and CRLF line endings are normalised before parsing.
D6  failures.jsonl is history across runs (append-only); manifest `failure_count` counts
    only this run. A failed article has no file on disk, so a re-run retries it.
D7  Exit codes: 0 = crawl completed (even with per-article failures); 2 = robots.txt
    disallows /docs/ (or llms.txt); 1 = robots.txt or llms.txt could not be fetched
    (or no contact configured). A robots.txt 404 means "allow all" (standard behaviour).
D8  Progress is printed every 50 articles and once more at the end. ETA = average time per
    processed article so far x articles remaining.

Other behaviour worth knowing:
- Polite delay (Crawl-delay or 1s) is enforced before *every* request, including
  robots.txt, llms.txt and retries.
- Up to 3 attempts. Retry on 429, 5xx, timeouts and transport errors. Backoff 2s, 4s;
  a Retry-After header (seconds or HTTP-date) overrides it, capped at 60s.
- Redirects are not followed (a 3xx is recorded as a failure), so we never land on a
  URL that wasn't checked against robots.txt.
"""

from __future__ import annotations

import argparse
import datetime as dt
import email.utils
import hashlib
import json
import os
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import httpx
import yaml

BASE_URL = "https://knowledge.catonetworks.com"
KB_HOST = "knowledge.catonetworks.com"
LLMS_TXT_URL = f"{BASE_URL}/llms.txt"
ROBOTS_URL = f"{BASE_URL}/robots.txt"
USER_AGENT_TEMPLATE = "CatoHomeTaskKBCrawler/1.0 (+mailto:{contact})"
CONTACT_ENV_VAR = "KB_CRAWLER_CONTACT"
ENV_FILE = Path(".env")

DEFAULT_OUT = "kb_snapshot"
DEFAULT_DELAY_S = 1.0
TIMEOUT_S = 20.0
MAX_ATTEMPTS = 3
BACKOFF_BASE_S = 2.0  # waits 2s after attempt 1, 4s after attempt 2
MAX_RETRY_AFTER_S = 60.0
PROGRESS_EVERY = 50

_LINK_RE = re.compile(r"^\s*-\s+\[(?P<title>.+)\]\((?P<url>[^\s)]+)\)")
_ARTICLE_PATH_RE = re.compile(r"^/docs/[^/]+\.md$")


# --------------------------------------------------------------------------- parsing


def parse_llms_txt(text: str) -> list[tuple[str, str]]:
    """Return (title, url) for every `- [Title](url)` line, in order, deduped by URL.

    Headings, blank lines, blockquotes and prose don't match the pattern and are ignored.
    """
    seen: set[str] = set()
    links: list[tuple[str, str]] = []
    for line in text.splitlines():
        m = _LINK_RE.match(line)
        if not m:
            continue
        url = m.group("url")
        if url in seen:
            continue
        seen.add(url)
        links.append((m.group("title").strip(), url))
    return links


def is_english_article_url(url: str) -> bool:
    """True for https://knowledge.catonetworks.com/docs/<slug>.md only (D2)."""
    parts = urlsplit(url)
    return parts.hostname == KB_HOST and bool(_ARTICLE_PATH_RE.match(parts.path))


def slug_from_url(url: str) -> str:
    """/docs/<slug>.md -> <slug> (D1). Only call on URLs that passed is_english_article_url."""
    return urlsplit(url).path.rsplit("/", 1)[1].removesuffix(".md")


def _read_block(lines: list[str], start: int) -> tuple[list[str], int] | None:
    """If lines[start] opens a `---` block that is closed later, return (body, next_index)."""
    if start >= len(lines) or lines[start].rstrip() != "---":
        return None
    for i in range(start + 1, len(lines)):
        if lines[i].rstrip() == "---":
            return lines[start + 1 : i], i + 1
    return None  # opened but never closed -> not front matter


def parse_front_matter(text: str) -> dict:
    """Parse the leading YAML front-matter block with yaml.safe_load (D5).

    Returns {} when there is no front matter at all. Raises yaml.YAMLError on invalid YAML,
    so the caller decides how loudly to complain.
    """
    text = text.lstrip("﻿").replace("\r\n", "\n")
    lines = text.split("\n")
    block = _read_block(lines, 0)
    if block is None:
        return {}
    body, nxt = block
    if not "\n".join(body).strip():
        # Empty leading block: look for a real block right after it (blank lines allowed).
        while nxt < len(lines) and not lines[nxt].strip():
            nxt += 1
        second = _read_block(lines, nxt)
        if second is None:
            return {}
        body = second[0]
    data = yaml.safe_load("\n".join(body))
    return data if isinstance(data, dict) else {}


def _json_scalar(value):
    """Make YAML-parsed values JSON-safe: dates -> ISO strings (D4)."""
    if isinstance(value, (dt.date, dt.datetime)):
        return value.isoformat().replace("+00:00", "Z")  # keep the source's "Z" form
    return value


def parse_retry_after(value: str | None, now: dt.datetime | None = None) -> float | None:
    """Retry-After as seconds: either delta-seconds or an HTTP-date. None if absent/invalid."""
    if not value:
        return None
    value = value.strip()
    if value.isdigit():
        return float(value)
    try:
        when = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if when.tzinfo is None:
        when = when.replace(tzinfo=dt.timezone.utc)
    now = now or dt.datetime.now(dt.timezone.utc)
    return max(0.0, (when - now).total_seconds())


# --------------------------------------------------------------------------- fetching


class FetchError(Exception):
    def __init__(self, message: str, attempts: int, status: int | None = None):
        super().__init__(message)
        self.attempts = attempts
        self.status = status


def _is_retryable_status(status: int) -> bool:
    return status == 429 or 500 <= status <= 599


class Fetcher:
    """Sequential GETs with a polite delay between requests, retries and backoff.

    `sleep` and `clock` are injectable so tests run instantly with a fake clock.
    """

    def __init__(
        self,
        client: httpx.Client,
        delay_s: float = DEFAULT_DELAY_S,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
        max_attempts: int = MAX_ATTEMPTS,
    ):
        self.client = client
        self.delay_s = delay_s
        self.sleep = sleep
        self.clock = clock
        self.max_attempts = max_attempts
        self._last_request_at: float | None = None

    def _wait_turn(self) -> None:
        if self._last_request_at is None:
            return
        remaining = self.delay_s - (self.clock() - self._last_request_at)
        if remaining > 0:
            self.sleep(remaining)

    def get(self, url: str) -> tuple[httpx.Response, int]:
        """Return (200 response, attempts used) or raise FetchError."""
        last_error = "unknown error"
        last_status: int | None = None
        for attempt in range(1, self.max_attempts + 1):
            self._wait_turn()
            retry_after: float | None = None
            try:
                resp = self.client.get(url)
            except httpx.TransportError as e:  # includes TimeoutException
                last_error, last_status = f"{type(e).__name__}: {e}", None
            else:
                if resp.status_code == 200:
                    return resp, attempt
                last_error, last_status = f"HTTP {resp.status_code}", resp.status_code
                if not _is_retryable_status(resp.status_code):
                    raise FetchError(last_error, attempt, last_status)
                retry_after = parse_retry_after(resp.headers.get("Retry-After"))
            finally:
                self._last_request_at = self.clock()

            if attempt < self.max_attempts:
                wait = retry_after if retry_after is not None else BACKOFF_BASE_S**attempt
                self.sleep(min(wait, MAX_RETRY_AFTER_S))
        raise FetchError(last_error, self.max_attempts, last_status)


# --------------------------------------------------------------------------- crawl


class CrawlAbort(Exception):
    def __init__(self, message: str, exit_code: int):
        super().__init__(message)
        self.exit_code = exit_code


@dataclass
class Article:
    title: str  # from llms.txt (fallback title, D4)
    url: str
    slug: str


def _utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _fmt_secs(s: float) -> str:
    s = int(round(s))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}"


def _atomic_write(path: Path, data: bytes) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def _read_contact() -> str | None:
    """KB_CRAWLER_CONTACT from the environment, else from a KEY=VALUE line in ./.env."""
    value = os.environ.get(CONTACT_ENV_VAR, "").strip()
    if not value and ENV_FILE.is_file():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            key, sep, val = line.partition("=")
            if sep and key.strip() == CONTACT_ENV_VAR:
                value = val.strip().strip("'\"")
    return value or None


def load_robots(fetcher: Fetcher) -> RobotFileParser:
    rp = RobotFileParser(ROBOTS_URL)
    try:
        resp, _ = fetcher.get(ROBOTS_URL)
        rp.parse(resp.text.splitlines())
    except FetchError as e:
        if e.status == 404:
            rp.parse([])  # no robots.txt -> everything allowed (D7)
        else:
            raise CrawlAbort(f"could not fetch {ROBOTS_URL}: {e}", exit_code=1) from e
    return rp


def _append_failure(path: Path, article: Article, error: str, attempts: int) -> None:
    record = {
        "url": article.url,
        "slug": article.slug,
        "error": error,
        "attempts": attempts,
        "timestamp": _utc_now_iso(),
    }
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def _manifest_entry(article: Article, data: bytes, http_status: int | None) -> dict:
    try:
        fm = parse_front_matter(data.decode("utf-8", errors="replace"))
    except yaml.YAMLError as e:
        print(f"  warning: bad front matter in {article.slug}: {e}", file=sys.stderr)
        fm = {}
    title = fm.get("title")
    title = str(title).strip() if title is not None else ""
    return {
        "slug": article.slug,
        "url": article.url,
        "title": title or article.title,
        "updated": _json_scalar(fm.get("updated")),
        "published": _json_scalar(fm.get("published")),
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "http_status": http_status,
    }


def crawl(out: Path, limit: int | None, client: httpx.Client, user_agent: str) -> dict:
    """Run the crawl and return the manifest. Raises CrawlAbort on fatal errors."""
    crawl_started = _utc_now_iso()
    articles_dir = out / "articles"
    articles_dir.mkdir(parents=True, exist_ok=True)
    failures_path = out / "failures.jsonl"

    # Fetch robots.txt with the default delay, then switch to its Crawl-delay if any.
    fetcher = Fetcher(client)
    robots = load_robots(fetcher)
    if not robots.can_fetch(user_agent, f"{BASE_URL}/docs/"):
        raise CrawlAbort("robots.txt disallows /docs/ for our user agent; aborting.", 2)
    crawl_delay = robots.crawl_delay(user_agent)
    fetcher.delay_s = float(crawl_delay) if crawl_delay is not None else DEFAULT_DELAY_S

    if not robots.can_fetch(user_agent, LLMS_TXT_URL):
        raise CrawlAbort("robots.txt disallows /llms.txt; aborting.", 2)
    try:
        llms_resp, _ = fetcher.get(LLMS_TXT_URL)
    except FetchError as e:
        raise CrawlAbort(f"could not fetch {LLMS_TXT_URL}: {e}", exit_code=1) from e
    llms_sha256 = hashlib.sha256(llms_resp.content).hexdigest()

    links = parse_llms_txt(llms_resp.text)
    articles = [
        Article(title=t, url=u, slug=slug_from_url(u))
        for t, u in links
        if is_english_article_url(u)
    ]
    discovered = len(articles)
    if limit is not None:
        articles = articles[:limit]
    total = len(articles)
    print(
        f"llms.txt: {len(links)} links, {discovered} English articles; crawling {total} "
        f"(delay {fetcher.delay_s:g}s)"
    )

    entries: list[dict] = []
    failure_count = 0
    t0 = time.monotonic()
    for done, article in enumerate(articles, start=1):
        path = articles_dir / f"{article.slug}.md"
        if path.exists():
            entries.append(_manifest_entry(article, path.read_bytes(), http_status=None))
        elif not robots.can_fetch(user_agent, article.url):
            failure_count += 1
            _append_failure(failures_path, article, "disallowed by robots.txt", attempts=0)
        else:
            try:
                resp, _ = fetcher.get(article.url)
            except FetchError as e:
                failure_count += 1
                _append_failure(failures_path, article, str(e), e.attempts)
                print(f"  FAILED {article.slug}: {e} after {e.attempts} attempt(s)")
            else:
                _atomic_write(path, resp.content)
                entries.append(_manifest_entry(article, resp.content, resp.status_code))

        if done % PROGRESS_EVERY == 0 or done == total:
            elapsed = time.monotonic() - t0
            eta = elapsed / done * (total - done)
            print(
                f"[{done}/{total}] failures={failure_count} "
                f"elapsed={_fmt_secs(elapsed)} eta={_fmt_secs(eta)}"
            )

    manifest = {
        "crawl_started": crawl_started,
        "crawl_finished": _utc_now_iso(),
        "user_agent": user_agent,
        "llms_txt_sha256": llms_sha256,
        "article_count": len(entries),
        "failure_count": failure_count,
        "articles": entries,
    }
    _atomic_write(
        out / "manifest.json",
        (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
    )
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Crawl Cato's public KB (English articles).")
    parser.add_argument("--limit", type=int, default=None, help="only crawl the first N articles")
    parser.add_argument("--out", default=DEFAULT_OUT, help=f"output dir (default {DEFAULT_OUT})")
    args = parser.parse_args(argv)
    if args.limit is not None and args.limit < 0:
        parser.error("--limit must be >= 0")

    contact = _read_contact()
    if not contact:
        print(
            f"ERROR: set {CONTACT_ENV_VAR} (env or .env) to the contact address for the "
            "User-Agent; refusing to crawl anonymously.",
            file=sys.stderr,
        )
        return 1
    user_agent = USER_AGENT_TEMPLATE.format(contact=contact)

    headers = {"User-Agent": user_agent}
    with httpx.Client(headers=headers, timeout=TIMEOUT_S, follow_redirects=False) as client:
        try:
            manifest = crawl(Path(args.out), args.limit, client, user_agent)
        except CrawlAbort as e:
            print(f"ERROR: {e}", file=sys.stderr)
            return e.exit_code
    print(
        f"done: {manifest['article_count']} articles, {manifest['failure_count']} failures "
        f"-> {Path(args.out) / 'manifest.json'}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
