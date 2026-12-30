# ADR-0001: Adopt the agent workflow kit in bot-skills

- Date: 2026-12-30
- Status: accepted

## Context

Agents working in this repo (various CLIs and models) drifted from the plan, said "done" without
proof, and had no machine check that an issue or PR carried the roadmap stage, spec anchor and
evidence. The workflow kit PRD (see `gitlab-agent-workflow-kit/`) defines one small set of files
and checks that works on GitHub and GitLab.

## Decision

Install the kit in this repo: `AGENTS.md` + `docs/rules/{cod,uaep,cto7}.md`, `docs/roadmap.md`
with stages, specs in `docs/specs/`, issue / PR / milestone-close templates carrying the
`traceability`, `uaep` and `cto7` blocks, `scripts/check.sh`, `scripts/trace_check.py` with tests,
`.github/workflows/agent-checks.yml`, and `.github/CODEOWNERS`.

## Options considered

- **Install the kit on a setup branch + PR (chosen)** — reviewable, CI (`lint`, `contract`,
  `traceability`) proves the setup before the owner merges; rollback is closing the PR.
- **Commit straight to `main`** — faster, but bypasses the very gate the kit introduces.
- **Do nothing / keep ad-hoc rules** — no evidence gate; the same drift returns.

## Consequences and how to undo it

- Every issue and PR now needs the three blocks filled; `python3 scripts/trace_check.py` exits
  0 only when they are valid (21–26 name what is missing).
- Branch protection on `main` still has to be switched on by the owner (required checks `lint`,
  `contract`, `traceability`, approvals, Code Owners, no admin bypass).
- Optional drift script (`scripts/trace_drift.py`) and the chain-view board are not built yet.
- Undo: close the setup PR, or revert the setup commit; the existing jobs, board and scripts are
  untouched by the kit.
