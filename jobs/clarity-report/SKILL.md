# clarity-daily-report
When:  daily, or on request — "clarity report", traffic, dead clicks
Steps:
 1. Check CLARITY_API_TOKEN in the env file (~/.hermes/.env); if missing, write the Not checked report and stop.
 2. Run: python3 jobs/clarity-report/clarity.py --out jobs/clarity-report/reports --days 1
 3. Open reports/<date>/report.md; read traffic, dead clicks, low-traffic pages.
 4. Log the run: python3 scripts/log_run.py qa clarity-daily-report done jobs/clarity-report/reports/<date>/report.md
 5. Commit and push.
Never: print the token; treat missing data as zero traffic; claim heatmaps were checked (the API has none — link to the Clarity UI).
Pitfalls: API allows 1–3 days per call and 10 calls/day/project — a run uses 2 calls (totals + URL); real keys are visitsCount, subTotal, distinctUserCount, Url; token loads from the env file or repo .env.
Proof: report.md + snapshot.json exist and were opened.
