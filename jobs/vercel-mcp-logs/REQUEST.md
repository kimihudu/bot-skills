# PRD: Vercel MCP Logs (daily)

## Objective

Give the team a daily read-only view of production health from Vercel: runtime errors, top log paths, and failed deployments for the Happy Hands projects.

## Scope

- Identify the Brampton, Vaughan and main Happy Hands projects via Vercel MCP `list_projects`.
- Pull 24-hour runtime errors and grouped runtime log counts for each project.
- Inspect the latest deployments and report any non-READY state with build logs.
- Write a Markdown report + JSON snapshot, with day-over-day changes when a previous snapshot exists.

## Out of scope

- Editing project settings, promoting/rolling back deployments, or changing environment variables.
- Accessing private customer data beyond what Vercel runtime logs expose.
- Treating unavailable data as zero errors.

## Outputs

- `reports/<date>/report.md`
- `reports/<date>/snapshot.json`
- A `runs.jsonl` row with the report proof.

## Schedule

Daily via `routines.csv` → `vercel-mcp-logs`, 1 run/day.
