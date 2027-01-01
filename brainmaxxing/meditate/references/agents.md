# Agent prompt specs for meditate

Each subagent is spawned with `delegate_task`, is **read-only**, and returns a structured markdown
report (no edits). Give each child the snapshot paths — it reads one file instead of every note.

## Common inclusions

- Brain snapshot: `/tmp/brain-snapshot.md` (read this one file for all brain content; parse `=== path ===` headers as the file list)
- Vault path: `/home/hermes/brain`
- Use file reads only for codebase verification; do not re-read individual notes/skills when a snapshot exists
- Return one structured markdown report, no preamble

## Auditor

Inputs: brain snapshot, Hermes memory/profile text, optional `AGENTS.md`.

Prompt spec:

- Parse the snapshot into a wikilink map using the `=== path ===` headers as the file list (orphan detection).
- Cross-reference notes against the current state of the machine/repo (only where a note names a file, tool, decision or command) — flag notes that are outdated.
- Flag each note as:
  - **Outdated** — names code, tools, patterns or decisions that no longer exist or changed
  - **Redundant** — says the same thing as another note
  - **Low-value** — fails: "would the agent reliably get this wrong without it, AND does it come up often or cause real damage?"
  - **Verbose** — same meaning in fewer words
  - **Orphaned** — on disk but not linked from any index or other note
- Audit memory/profile for stale session state, completed-work entries, and entries duplicated in the vault.
- Report separated into Brain / Memory / AGENTS.md findings: what, why, suggested action (update, merge, condense, delete).

## Reviewer

Inputs: brain snapshot, skills snapshot (`/tmp/skills-snapshot.md`), auditor report, principles list from `principles.md`.

Single agent, three sections; skip notes the auditor flagged for deletion.

**1. Synthesis** — propose missing `[[wikilinks]]`; flag conflicting principles and how to clarify the boundary; propose rewording where a note's link to a principle is unclear. Do NOT propose merging principles.

**2. Distillation** — recurring patterns in notes that reveal an unstated principle. A valid new principle must be (1) genuinely independent, (2) evidenced by 2+ separate notes, (3) actionable. Each: insight, evidence (which notes), why independent, suggested path under `principles/`.

**3. Skill review** — for each skill: contradicts a principle? misses a structural enforcement chance (lint/script/check instead of prose)? duplicates a mechanism? missing a principle that would improve reliability? Frontmatter `description` should keep only distinctive triggers + core purpose (max 60 chars). Prioritise structural enforcement over text.

## Report template

```
## Audit Results — Brain
- X notes flagged (Y outdated, Z redundant, V low-value, U verbose, W orphaned)
- [each with one-line reason]

## Audit Results — Memory
- X entries flagged (stale / duplicate / verbose)

## Audit Results — AGENTS.md (if present)
- X sections flagged

## Synthesis
- [missing links, tensions]

## Distillation
- [proposed principles with evidence count]

## Skill Review
- [skill: finding -> proposed change]

## Consolidated actions
- [what to delete / merge / condense / add — owner approves before applying]
```
