# Vercel MCP Logs

Daily read-only check of the Happy Hands Vercel projects using the official Vercel MCP server (`https://mcp.vercel.com`).

## What it checks

- Runtime errors for the last 24 hours, per project.
- Runtime log volume grouped by request path and level.
- Latest deployments; flag anything not `READY` and pull build logs for a failed deployment.

## Requirements

- Vercel MCP connected with OAuth, with access to the Happy Hands team/projects.
- The MCP tools `list_projects`, `get_runtime_errors`, `get_runtime_logs`, `list_deployments`.
- If the connection is missing or unauthorized, write **Not checked** — never report zero errors.

## Output

`reports/<date>/report.md` and `reports/<date>/snapshot.json`.

## Schedule

Registered in `routines.csv` as `vercel-mcp-logs`, one run per day.
