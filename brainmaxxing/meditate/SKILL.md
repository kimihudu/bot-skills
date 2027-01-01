---
name: meditate
description: "Use when auditing and pruning the ~/brain vault and skills."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [brain, meditate, audit, prune, principles, skills]
---

## When to Use

Run when the brain vault has accumulated content, after a busy week, or when the owner says
"meditate" / "audit the brain". Reviews brain notes, always-on memory and skills for stale,
redundant or low-value content; surfaces missing principles and skill improvements.

# Meditate — audit and evolve the brain

**Quality bar:** a note earns its place if it is **high-signal** (the agent would reliably get it
wrong without it), **high-frequency** (most sessions / most tasks of a type), or **high-impact**
(getting it wrong causes real damage). Everything else is noise.

## Process

### 1. Build snapshots

```bash
sh /home/hermes/brain/tools/snapshot.sh /home/hermes/brain /tmp/brain-snapshot.md
sh /home/hermes/brain/tools/snapshot.sh /home/hermes/.hermes/skills /tmp/skills-snapshot.md
```

Files are delimited with `=== path/to/file.md ===`. The always-on memory/profile is in the system
prompt (MEMORY / USER) or `~/.hermes/memories/` — read that too.

### 2. Auditor (blocking)

Spawn one subagent with `delegate_task` — prompt spec in `references/agents.md` § Auditor.
Inputs: brain snapshot, memory/profile text, `AGENTS.md` (if any). It returns a report of outdated /
redundant / low-value / verbose / orphaned notes.

**Early-exit gate:** fewer than 3 actionable items → skip the reviewer and go to step 4.

### 3. Reviewer

Spawn one subagent with `delegate_task` — prompt spec in `references/agents.md` § Reviewer.
Inputs: brain snapshot, skills snapshot, auditor report, link list of `principles.md`.
Three sections in one pass: synthesis (missing wikilinks, tensions), distillation (candidate new
principles — must be independent, evidenced by 2+ notes, actionable), skill review (contradictions,
missed structural enforcement, redundant instructions, frontmatter bloat).

### 4. Review with the owner

Present the consolidated report (format in `references/agents.md`). **Ask before deleting or
merging anything** — the owner confirms each change; then apply the approved items.

### 5. Route skill-specific learnings

Findings about how a skill works go into that skill's `SKILL.md` / `references/` (patch it with
`skill_manage`; read the skill first to avoid duplication).

### 6. Apply approved changes

- outdated → update or delete · redundant → merge into the stronger note, delete the weaker
- low-value → delete · verbose → condense in place
- missing links → add `[[wikilinks]]` · tensions → reword to clarify boundaries
- new principles → only from distillation, only if genuinely independent; write `principles/<slug>.md`
  and update `principles.md` · merge principles that are subsets of each other
- memory/profile: rewrite or remove stale entries (respect the character budget)

### 7. Housekeep

```bash
sh /home/hermes/brain/tools/auto-index.sh
```

Confirm every vault file is reachable from `index.md`; plan links stay in `plans/index.md`.

## Summary (end of reply)

```
## Meditate Summary
- Pruned: [N notes deleted, M condensed, K merged]
- Extracted: [N new principles, one-line + evidence count each]
- Skill review: [N findings, M applied]
- Housekeep: [index/memory cleaned]
```
