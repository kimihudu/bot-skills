# Vercel MCP Logs — 2026-12-30

**Status:** Partial — team-scoped token valid; runtime logs not accessible; Vercel MCP OAuth pending

## Summary

The Vercel access token is present and works for project and deployment reads. Runtime logs are denied by Vercel (`403 permission_denied`), so this report does **not** claim zero runtime errors.

## Token / project check

- Token found in `~/.hermes/.env` and accepted by the Vercel API.
- Vercel reports the token is **team-scoped** (“this endpoint requires a token for your personal account. The current token is scoped to a team”).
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

## Vercel MCP

- Official Vercel MCP server (`https://mcp.vercel.com`) install was initiated in Hermes.
- OAuth requires a Vercel sign-in in the host browser; this browser is not signed in.
- Sending the API token as a Bearer token to `mcp.vercel.com` returns `401 invalid_token`; the MCP server requires OAuth, not the access token.

## What is needed

- A **personal account** Vercel token (Account Settings → Tokens, scope Personal Account) with access to the team, **or** a team-scoped token whose user has the required runtime-log/observability role. The current token is team-scoped and still gets 403.
- Complete Vercel MCP OAuth with a Vercel user who has observability access (needed for the MCP tool path).

Once runtime-log access is granted, rerun `vercel-mcp-logs` to fetch the 24-hour error clusters and grouped runtime logs.

## Files

- Snapshot: `jobs/vercel-mcp-logs/reports/2026-12-30/snapshot.json`
