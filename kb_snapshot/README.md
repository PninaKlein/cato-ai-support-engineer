# KB snapshot (pinned, 2026-12-01)

A frozen copy of Cato Networks' public knowledge base (https://knowledge.catonetworks.com),
used as the only source for retrieval. Nothing here is edited by hand: each article is the
raw Markdown exactly as the site served it.

## How it was made
- Command: `python -m src.ingestion.crawl` (design: `docs/adr/002-kb-ingestion.md`).
- Crawl: 2026-12-01 09:53:14Z to 10:24:04Z (UTC), one sequential run, 1 request per second,
  robots.txt checked (it allows everything), User-Agent `CatoHomeTaskKBCrawler/1.0` with a
  contact address.
- Discovery: the site's `llms.txt` index, sha256 `a28b57470551c862a95fcdee76edf6acb323ffd2192279c8d99a9b30e8306103`.
  It listed 1537 English article URLs (`/docs/<slug>.md`).

## What's here
| Path | Content |
|---|---|
| `articles/<slug>.md` | 1536 articles, raw Markdown with YAML front matter, byte-for-byte |
| `manifest.json` | crawl times, User-Agent, llms.txt sha256, and per article: slug, url, title, updated, published, sha256, bytes, http_status |
| `failures.jsonl` | the URL that could not be fetched (one line) |

Every `sha256` in the manifest matches its file. The contact address in the recorded User-Agent is redacted (`contact-redacted`); the crawler reads it from `KB_CRAWLER_CONTACT` in `.env`.

## Known gaps and quirks
- **1 of 1537 articles is missing:** `configuring-dts-identity-sso-for-your-account-ea`
  (the Early Availability version of "Configuring DTS Identity SSO for your Account").
  The site answers HTTP 301 and redirects to `/docs/configuring-dts-identity-sso-ea.md`, which
  returns HTTP 404 (checked by hand on 2026-12-01). The crawler does not follow redirects,
  so this is logged as a failure. The page looks retired: its general-availability
  version, `configuring-dts-identity-sso` ("Configuring DTS Identity SSO", updated 2026-11-02),
  is in the snapshot. `ea-documentation.md` still links to the old EA URL.
- **10 entries have `http_status: null`:** the first 10 articles in llms.txt were downloaded
  by a `--limit 10` test run at 09:45Z, minutes before the full crawl. The full crawl
  resumed from those files instead of downloading them again, and the crawler records
  `null` for files it read from disk. Their content and hashes are as the site served them.
- **The site has changed since:** later the same day llms.txt listed one more article
  (`how-to-remove-windows-sdp-client-user-profiles`). This snapshot is pinned to the
  morning version and does not include it.
- `updated`/`published` are `null` for index pages, which don't have these fields.
