# Brainmaxxing (Hermes adaptation)

Adapted from [poteto/brainmaxxing](https://github.com/poteto/brainmaxxing) (MIT) — a markdown memory
vault + learning-loop skills. Running setup on this droplet:

- Vault: `/home/hermes/brain` (`index.md`, `principles.md` + 16 `principles/`, `hermes/`, `plans/`, `tools/`)
- Skills installed under `~/.hermes/skills/brain/` (this folder is the repo mirror):

| Skill | Purpose |
|---|---|
| `brain` | read/write conventions for the vault (one topic per file, wikilinks, durability test) |
| `reflect` | end of session: route lessons to brain / skills / structural checks / backlog |
| `meditate` | audit vault + memory + skills; auditor/reviewer subagents via `delegate_task`; owner approves deletions |
| `ruminate` | mine past sessions with `session_search` for uncaptured patterns |
| `plan` | phased plans in `brain/plans/` grounded in principles (planning only) |
| `review` | principle-grounded code / PR / plan review with numbered issues + verdict |

Hermes replacements for the Claude Code hooks:

- `SessionStart` injection → a memory entry pointing at `/home/hermes/brain/index.md` (always injected)
- `PostToolUse` auto-index → `tools/auto-index.sh` run by crontab hourly at :05 (and by hand after edits)
- Claude `TaskCreate`/`Task`/`AskUserQuestion` → `todo_list` / `delegate_task` / `clarify`

Tools: `tools/auto-index.sh` (rebuilds `index.md`, idempotent), `tools/snapshot.sh` (concatenates a
directory into one snapshot for audit prompts).
