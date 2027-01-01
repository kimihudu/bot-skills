---
name: plan
description: "Use when planning a multi-file task into ~/brain/plans."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [brain, plan, planning, roadmap, principles]
---

## When to Use

Use for medium-to-large tasks: 3+ files, new architecture, several valid approaches, unclear scope,
or when the owner says "plan this" / "break this down". Not for small fixes (1–2 files, obvious edit).
**Planning only — do not implement; the plan file is the deliverable.**

# Plan

Plans live in `/home/hermes/brain/plans/` and are grounded in the principles in
`/home/hermes/brain/principles.md`.

## Step 0 — Triage complexity

- Trivially small → tell the owner it doesn't need a plan; stop (do not implement).
- Spans 3+ files, new architecture, multiple approaches, unclear scope, or explicitly asked → continue.

## Step 1 — Load principles

Read `/home/hermes/brain/principles.md`, follow every `[[wikilink]]` and read each principle file
fresh. They govern every plan decision. Do not rely on memorised summaries.

## Step 2 — Scope and constraints

Resolve ambiguity before exploring the codebase — use `clarify` (one question at a time) when the
answer changes the plan: scope in/out, constraints (dependencies, platforms, existing patterns),
what "done" looks like. If the request is already clear, state the boundaries briefly and move on.

## Step 3 — Explore context with subagents

For big explorations use `delegate_task` (parallel, one per area) — do not read a whole large
codebase in the main context. Ask each child for: existing code in affected areas, patterns and
conventions, dependencies, architecture, tests and types. Keep the result to a short report.

## Step 4 — Domain skills

Check available skills (`skills_list`) for ones matching the plan's domain and load them
(`skill_view`) — incorporate their guidance into the plan.

## Step 5 — Write the plan

Create `brain/plans/NN-slug-name.md` for a small plan, or a directory for 3+ phases:

```
/home/hermes/brain/plans/42-mvp/
├── overview.md
├── phase-1-scaffold.md
├── phase-2-…​.md
└── testing.md
```

Then add a link to the new overview in `brain/plans/index.md` (not `brain/index.md` — that is
auto-generated).

### Phase sizing

- One function/type + tests, or one fix, per phase — not "one file" or "one component".
- Max 2–3 files per phase; prefer 8–10 small phases over 3–4 large ones.
- If a phase lists more than 5 test cases or 3 functions, split it.

### Overview file

Context (problem and why) · Scope (in/out) · Constraints (technical/platform/dependency/pattern) ·
Applicable skills (by name) · Phases (ordered `[[plans/…]]` links) · Verification (commands).

### Phase files

Back-link to the overview · Goal · Changes (files, high-level) · Data structures (one-line sketch) ·
Verification. Keep plans high-level: what and why, not code snippets. Infrastructure and shared
types first; each phase independently shippable.

For existing-code changes apply `redesign-from-first-principles`: "if we built this from scratch
with this requirement, what would we build?". For architectural decisions sketch 2–3 alternatives
in the overview's constraints and say which was chosen and why.

## Step 6 — Verification strategy

Every phase needs **static** (types, lint, conventions, tests written and passing) and **runtime**
verification (manual path, automated tests, edge cases, UI screenshot when relevant). "It compiles"
is not verification — say how to **prove** it works (`principles/prove-it-works`).

## Step 7 — Update the plans index

Add the wikilink to `/home/hermes/brain/plans/index.md`.

## Step 8 — Present the plan

Summarise phases, scope, skills and verification; ask the owner to review the plan files. **Stop —
do not start implementing.**
