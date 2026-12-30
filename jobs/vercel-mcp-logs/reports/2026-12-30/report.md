# Vercel MCP Logs — 2026-12-30

**Status:** Partial — Vercel token valid; runtime logs not accessible

## Summary

The Vercel access token is present and works for project and deployment reads. Runtime logs are denied by Vercel (`403 permission_denied`), so this report does **not** claim zero runtime errors.

## Token / project check

- Token found in `~/.hermes/.env` and accepted by the Vercel API.
- Project: **`happyhandspottery-v2`**
  - Project ID: `prj_MBot2whW8vGakAVgNOJ0p07RdDwz`
  - Team ID: `team_054y7Uh819Y00F9WJzszZ2P7`
  - Last updated: `2026-12-29T14:20:34Z`

## Deployments — last 10

- Latest deployment: `dpl_CZxcv5oE1Zn3XJZUNrC7X9jCfCEV` — **READY** (staged, 2026-12-29 19:17 UTC)
- Production deployment: `dpl_4tLcTPpt8j26v6o1sSwFMmopKkb2` — **READY / PROMOTED** (2026-12-29 14:20 UTC)
- Last 10 states: **5 READY, 5 CANCELED, 0 ERROR/FAILED**
- The canceled builds are not failed deployments, but the repeated cancel pattern is worth monitoring.

## Runtime logs — blocked

- `vercel logs --project happyhandspottery-v2 --scope team_054y7Uh819Y00F9WJzszZ2P7 --since 24h` returns:
  - `403 permission_denied`: “You don't have access to runtime logs for this project.”
- The REST `runtime-logs` stream opened but returned no data before the read timeout.
- Deployment build events are accessible and return 200.

## What is needed

- A Vercel token with runtime-log/observability access for the team (create a Full Account or appropriately scoped team token, not a project-only/Connect token), **or**
- Complete Vercel MCP OAuth with a user who has observability access.

Once runtime-log access is granted, rerun `vercel-mcp-logs` to fetch the 24-hour error clusters and grouped runtime logs.

## Files

- Snapshot: `jobs/vercel-mcp-logs/reports/2026-12-30/snapshot.json`
