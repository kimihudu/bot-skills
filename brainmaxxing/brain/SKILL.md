---
name: brain
description: "Use when reading or writing ~/brain memory notes."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [brain, memory, vault, obsidian, notes, principles]
---

## When to Use

Use whenever a lesson or knowledge should persist across sessions: writing or updating a note in
`/home/hermes/brain`, looking something up before a task, or answering "add to brain" / "remember".

# Brain (persistent memory vault)

Persistent memory across sessions at **`/home/hermes/brain`** — a markdown Obsidian-style vault.
Every agent and session reads it; low-quality or speculative content degrades everything downstream.
Before adding anything ask: *does this genuinely improve how the system operates?* If not a clear yes, don't write it.

(Based on poteto/brainmaxxing; adapted to Hermes paths and tools.)

## Before writing

Read `/home/hermes/brain/index.md` first, then the relevant entrypoint:

- `principles.md` for principle updates (then the linked `principles/*.md` files)
- `hermes/` for this droplet's runtime / repo knowledge
- `plans/index.md` for plans

For directories without a dedicated index file, scan nearby files directly and edit an existing note when possible.

## Structure

```
/home/hermes/brain/
├── index.md          <- root entry point, links to everything (auto-generated)
├── principles.md     <- index for principles/
├── principles/       <- engineering and design principles
├── hermes/           <- this setup's runtime, repos, gotchas
├── plans/            <- feature plans (index.md + NN-slug/ or NN-slug.md)
└── tools/            <- auto-index.sh, snapshot.sh
```

Rules:

- One topic per file (e.g. `hermes/bot-skills-repo.md`), not a mega-file.
- Keep the existing entrypoints: `index.md`, `principles.md`, `plans/index.md`.
- New top-level category → add an index-style entrypoint (links only, no inlined content).
- Every note must be reachable from `index.md`.
- File names lowercase hyphenated; plain markdown with `# Title`, no frontmatter; bullets over prose; keep notes under ~50 lines.

## Wikilinks

`[[section/file-name]]` (no `.md`). Same directory first, then relative path, then vault root.
Heading anchors (`[[file#heading]]`) are allowed in prose.

## After writing

Regenerate the index (idempotent; also runs hourly from crontab):

```bash
sh /home/hermes/brain/tools/auto-index.sh
```

It rewrites `index.md` from the files on disk (bare `[[wikilinks]]`, grouped by top-level dir; `principles.md` stays under Principles).
Add a new plan link to `plans/index.md` by hand — the auto-index does not write descriptions.

## Durability test

"Would I put this in the prompt for a *different* task?"

- Yes → write to `/home/hermes/brain/`.
- No, plan-specific → update the plan file.
- No, skill issue → patch the skill (`skill_manage`).
- No, needs follow-up → file a todo / put it in `docs/handoffs/`.

Always-on facts (identity, environment one-liners) belong in Hermes memory, not only the vault.
Secrets never go in the vault, memory or chat.

## Maintenance

- Delete outdated or subsumed notes; merge overlapping notes before adding new ones.
- Run the `meditate` skill when the vault has grown or feels noisy.
