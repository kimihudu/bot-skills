---
name: reflect
description: "Use when wrapping up a session to save lessons to ~/brain."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [brain, reflect, memory, learning, wrap-up]
---

## When to Use

Run at the end of a session, after the owner corrects you, or after gaining notable codebase /
environment knowledge ("reflect", "remember this").

# Reflect — persist session learnings

Review the current conversation and route each learning to where it has the most impact:
`/home/hermes/brain/`, a skill, structural enforcement, or a backlog item.

## Process

1. Read `/home/hermes/brain/index.md` to see what notes already exist.
2. Scan this conversation for:
   - mistakes made and corrections received
   - owner preferences and workflow patterns
   - codebase / environment knowledge (architecture, gotchas, patterns)
   - tool or API quirks discovered
   - decisions made and their rationale
   - friction in skill execution, orchestration or delegation
   - repeated manual steps that should become a script or skill step
3. Skip anything trivial or already captured.
4. Route each learning (see Routing).
5. Run `sh /home/hermes/brain/tools/auto-index.sh` if any brain file was added or removed.

## Routing

**Structural enforcement check first** — can the lesson be a script check, validator, cron, rule in `AGENTS.md` or config, instead of a note? If yes, build that and skip the brain note (`principles/encode-lessons-in-structure`).

- **Brain notes** (`~/brain/<topic>/<slug>.md`) — default destination; use the `brain` skill conventions; one topic per file; update existing notes before creating new ones.
- **Skill improvements** — if the lesson is about how a skill works (steps, edge cases, commands), patch that skill with `skill_manage(action='patch')` right away.
- **Memory (always-on)** — only identity/environment facts that apply to every session regardless of task.
- **Backlog** — follow-up work that can't be done now: file in the repo issue list / `docs/handoffs/` / tasks.

## Summary (end of reply)

```
## Reflect Summary
- Brain: [files created/updated, one line each]
- Skills: [skill files modified, one line each]
- Structural: [rules/scripts/checks added]
- Todos: [follow-up items]
```

Never write secrets, raw tokens, or guessed facts. Quote the owner's correction when it carries the signal.
