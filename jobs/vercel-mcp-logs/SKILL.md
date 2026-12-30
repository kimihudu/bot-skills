# vercel-mcp-logs
When:  daily, or on request — "vercel logs" / "check Vercel MCP logs"
Steps:
 1. Confirm the Vercel MCP tools are available (list_projects, get_runtime_errors, get_runtime_logs, list_deployments). If not, write "Not checked — Vercel MCP authorization required" and stop.
 2. Call list_projects; identify the Happy Hands projects (happyhandspottery.ca, bra., vau.) and record each projectId + teamId.
 3. For every project, call get_runtime_errors(projectId, teamId, since="24h"); summarise total errors, top routes/messages, and first/last seen.
 4. Call get_runtime_logs(projectId, teamId, since="24h", group_by="requestPath") and group_by="level"; list the top routes and log levels.
 5. Call list_deployments(projectId, teamId, limit=5) for each project; flag any deployment not in READY state. If the latest failed, fetch its build logs.
 6. Write jobs/vercel-mcp-logs/reports/<date>/report.md + snapshot.json with per-project counts. Show the change from the previous day when a prior snapshot exists.
 7. Log the run: python3 scripts/log_run.py seo vercel-mcp-logs <done|needs_approval> jobs/vercel-mcp-logs/reports/<date>/report.md
 8. Commit and push.
Never: treat missing auth, 401 or 429 as zero errors; change deployments or project settings; guess project IDs or team IDs; expose secrets or log tokens.
Proof: report.md + snapshot.json exist and were opened; a runs.jsonl row with the report path.
