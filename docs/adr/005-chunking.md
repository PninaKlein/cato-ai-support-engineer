# ADR-005: Chunking

- **Status:** Accepted
- **Date:** 2026-12-02

## Context
Every technical answer must cite a specific article and, where possible, a section. The snapshot has 1,536 articles (median ~640 words, max ~9,400) with about 9,700 H2/H3 sections.

## Options considered
1. **Heading-aware sections**: chunks match the "article + section" citation; KB is well structured / small sections need merging, long ones splitting.
2. **Fixed token windows with overlap**: simple / cuts across sections, so no clean section citation.
3. **Whole articles**: trivial / long articles bury the answer and blur the embedding.

## Decision
Split each article on H2/H3 headings; merge sections under ~50 tokens into the next, split sections over ~400 tokens on paragraph boundaries. Before splitting, strip the shared "Documentation Index" block and image links. Each chunk is prefixed with `title > section` and carries metadata: slug, section, url, updated, sha256. Policy documents are chunked the same way (id = POL-*).

## Why
- Section chunks are exactly the citation unit the brief asks for.
- The title prefix keeps short sections searchable on their own.

## Consequences
About 12k chunks. Chunking reads only the raw snapshot, so it can change without a re-crawl.
