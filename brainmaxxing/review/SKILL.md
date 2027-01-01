---
name: review
description: "Use when reviewing code, PRs or plans against principles."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [brain, review, code-review, principles, pr]
---

## When to Use

When the owner asks to review, critique or assess a change, PR, branch diff or plan
("review this", "code review", "check this"). **Do NOT make changes — the review is the deliverable.**

# Review

Principle-grounded review. Grounded in `/home/hermes/brain/principles.md`.

## Step 1 — Load principles

Read `/home/hermes/brain/principles.md`; follow every `[[wikilink]]` and read each principle file
fresh. Do not use memorised content. Refer back to them when judging issues.

## Step 2 — Scope

Infer what to review from context (owner's message, recent diff, referenced plan/PR). Ask only if
nothing can be inferred. Auto-detect size:

- **BIG** — 50+ lines changed, 3+ files, or new architecture: all sections, at most 4 issues each.
- **SMALL** — below that: one issue per section.

## Step 3 — Gather context

Small change: read the files directly. Big change: delegate exploration with `delegate_task`
(files touched, callers, dependencies, relevant types/tests).

## Step 4–5 — Review sections

1. **Plan alignment** — does the change match the issue/plan/scope? (skip if no plan)
2. **Architecture** — boundaries, coupling, data flow, bottlenecks, security (auth, data access, API boundaries)
3. **Code quality** — organisation, duplication (be aggressive), error handling and missing edge cases,
   over-/under-engineering, technical-debt hotspots
4. **Tests** — coverage gaps, assertion strength, edge cases, failure paths; new behaviour needs new tests
   that assert outcomes, not implementation details
5. **Performance** — N+1 access, memory, caching, slow/high-complexity paths
6. **Principle compliance** — for each changed file: bolted-on changes instead of redesign,
   missing verification, unnecessary complexity (see the loaded principles)

## Step 6 — Issue format

Number every issue; for each: what is wrong (file:line), severity (**high** blocks acceptance ·
**medium** worth fixing · **low** style), 2–3 lettered options (include "do nothing" where
reasonable) with effort / risk / impact / maintenance, a recommended option mapped to a principle,
and ask whether the owner agrees or wants a different direction.

- **high** — incorrect behaviour, missing tests for new behaviour, scope violation on core files,
  a principle violation that changes architecture.
- **medium** — worth fixing, not blocking alone; several may trigger rejection.
- **low** — style, docs, minor.

## Step 7 — Verdict

**Accept** · **Accept with notes** (low only) · **Revise** (high; give exact file, line context and
principle). Present all sections together, wait for direction; do not assume timeline or priorities.
