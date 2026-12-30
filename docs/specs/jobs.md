# Daily jobs system

How the Happy Hands bot team runs its daily jobs and publishes the results.

## Jobs registry

`jobs.json` lists every job: `id`, `name`, `callout`, `what`, optional `report` path. Each job lives in
`jobs/<slug>/` with `REQUEST.md` (the brief), `SKILL.md` (the steps), `README.md` (how to run) and a
script when the steps are fixed.

## Run log

`runs.jsonl` gets one JSON line per run, written by `scripts/log_run.py BOT TASK done|failed|needs_approval PROOF`.
`done` requires a non-empty proof path. After appending, `log_run.py` rebuilds `index.html` so the
"Last run" column is never stale.

## Routine

`routines.csv` holds `name,runs_per_day,read_by_someone,has_event,long_chat,fixed_steps`.
The job board shows the cadence column from it (daily ≥ 1/day, weekly ≥ 0.1, otherwise monthly).
Nothing is scheduled in Hermes cron unless the owner asks; jobs run when called.

## Job board

`scripts/build_index.py` builds `index.html` (GitHub Pages) from `jobs.json`, `runs.jsonl` and
`routines.csv`: callout, job, routine, last run (UTC), result, report link. `graph/index.html` reads
`usage.json`, `jobs.json`, `runs.jsonl` and report markdown live from raw.githubusercontent.com.

## Daily jobs

Current daily routines: `qa-website`, `aeo-website-check`, `product-daily-audit`, `clarity-daily-report`,
`vercel-mcp-logs`, `domain-email-auth`.
