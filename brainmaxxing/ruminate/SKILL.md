---
name: ruminate
description: "Use when mining past sessions for uncaptured patterns."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [brain, ruminate, history, session-search, patterns]
---

## When to Use

Run occasionally (weekly/monthly) or when the owner says "ruminate" / "mine my history".
Mines past Hermes sessions for patterns `reflect` missed: corrections, repeated preferences,
knowledge that was never captured. Complements `reflect` (this session) and `meditate` (vault audit).

# Ruminate

## Process

### 1. Read the brain

```bash
sh /home/hermes/brain/tools/snapshot.sh /home/hermes/brain /tmp/brain-snapshot-ruminate.md
```

List the topics already captured (this is what analysis must skip).

### 2. Find past conversations

Hermes stores sessions in its state DB; use the deferred **`session_search`** tool
(`tool_search` → `tool_describe` → `tool_call`). Search for likely-signal anchors:

- corrections: `"no" "don't" "instead" "wrong" "stop" "never mind"`
- preferences: `"I prefer" "always" "from now on" "remember"`
- failures: `"error" "failed" "429" "blocked" "timeout"`
- repeated tasks: job names, `"update"`, `"again"`

Search several queries; read the promising sessions with `detail='full'`. Note the session id and
the quote that carries the signal.

### 3. Extract findings

For each session look for: user corrections, recurring preferences, technical learnings
(environment / codebase / gotchas), workflow patterns, friction, wished-for capabilities.

### 4. Filter aggressively

Keep a finding only if it passes one of:

- **Frequency** — appeared in multiple sessions, or the same correction was repeated
- **Factual accuracy** — something in the brain is now wrong (always worth fixing)
- **Impact** — not capturing it causes repeated wasted effort

One-off corrections are usually not brain entries; the brain captures patterns, not incidents.
Prefer 3 high-signal findings over 9 with noise; prefer updating an existing note.

### 5. Present, then apply on approval

Table: finding | frequency/evidence (quote the owner's words) | proposed action. Be honest about
one-offs. Route skill-specific findings to that skill's `SKILL.md` (`skill_manage` patch). Apply
only what the owner approves, using the `brain` skill conventions; then
`sh /home/hermes/brain/tools/auto-index.sh`.

### 6. Clean up

Remove temp snapshots (`/tmp/brain-snapshot-ruminate.md`) and any scratch extraction files.

## Guidelines

- Most conversations are low-signal (automated jobs, trivial exchanges, already-captured facts).
- Prefer reduction: a special case of an existing principle updates the note, it does not add one.
- Quote the owner when a finding comes from a direct correction.
