# Knowledge Net Schema

## Namespace

Keep generated notes under:

```text
Knowledge/
├── Indexes/
├── Events/
├── Patterns/
├── Runbooks/
└── Sources/
```

Do not reorganize unrelated vault content.

## Frontmatter

Every generated knowledge note must have:

```yaml
---
id: kn-YYYYMMDD-short-slug
type: event
status: provisional
confidence: medium
title: Human-readable title
created: 2026-07-12
updated: 2026-07-12
topics:
  - release-engineering
sources:
  - thread://example
related:
  - kn-related-note
aliases:
  - Alternate title
---
```

Required values:

- `id`: stable and unique across `Knowledge/`.
- `type`: `event`, `pattern`, `runbook`, `index`, or `source`.
- `status`: `provisional`, `validated`, `superseded`, or `deprecated`.
- `confidence`: `low`, `medium`, or `high`.
- `title`, `created`, and `updated`: human-readable note metadata.
- `sources`: source URLs, Codex thread URIs, repository paths, or workflow links.

Use `[[wikilinks]]` for internal notes and Markdown links for external sources.

## Note types

### Event

Record what happened, symptoms, evidence, diagnosis, actions, verification, and remaining uncertainty.

### Pattern

Record a reusable lesson: context, failure mode, diagnostic signals, recommended approach, tradeoffs, and linked evidence.

### Runbook

Record a repeatable procedure with prerequisites, steps, verification, failure handling, and rollback or escalation guidance.

### Index

Provide navigation links and short descriptions. The main hub should link to active patterns, runbooks, recent events, and unresolved knowledge questions.

### Source

Capture provenance for external pages, Codex threads, GitHub runs, repository files, or other evidence when the source needs its own durable reference.
