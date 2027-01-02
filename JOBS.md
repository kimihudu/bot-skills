# Daily job menu

Call one by saying the **callout** in chat. Hermes loads the job's skill (`jobs/<job>/SKILL.md`), runs the steps, writes the report, and logs the run to `runs.jsonl`.

| Callout | Job ID | What you get | Script | Latest report |
|---|---|---|---|---|
| `Harness loop` | harness-loop | Loop-written router harness: 3B editor proposes 8 edits/round from failure logs, frozen exec model scores each on the held-out 39-item exam, best promoted; rewrites `jobs/harness-loop/harness/router.md` | `python3 jobs/harness-loop/loop.py --config jobs/harness-loop/config.json --out jobs/harness-loop/reports` | `jobs/harness-loop/reports/2027-01-02/report.md` |
| `Workshops count` | workshops-courses | Daily count + price stats of every workshop and course per location · living `index.md` + daily report | `capture.js` (browser) → `python3 jobs/workshops-courses/track.py --capture <raw.json> --out jobs/workshops-courses/reports --index jobs/workshops-courses/index.md --index-json jobs/workshops-courses/index.json` | `jobs/workshops-courses/reports/2026-12-31/report.md` |
| `QA site` | qa-website | 404/5xx scan on all 3 homepages, image loads, Vaughan copy/slug bugs | browser (no script) | `jobs/qa-website/reports/2026-12-27-qa-recheck.md` |
| `AEO check` | aeo-website-check | AEO + GBP scorecard for Brampton & Vaughan | `python3 jobs/aeo-gbp-grader/grader.py --config jobs/aeo-gbp-grader/locations.json --out jobs/aeo-gbp-grader/reports` | `jobs/aeo-gbp-grader/reports/2026-12-27/report.md` |
| `Check products` | product-daily-audit | Price + product-info audit on both shops | `python3 jobs/product-audit/audit.py --config jobs/aeo-gbp-grader/locations.json --out jobs/product-audit/reports` | `jobs/product-audit/reports/2026-12-27/report.md` |
| `Clarity report` | clarity-daily-report | Traffic, dead clicks, low-traffic pages | `python3 jobs/clarity-report/clarity.py --out jobs/clarity-report/reports --days 1` | `jobs/clarity-report/reports/2026-12-27/report.md` |
| `Trends` | daily-trend-research | 5–7 pottery/art trends with social, product and service ideas | research (no script) | `2026-12-27-pottery-art-trends.md` |
| `GBP check` | gmb-daily-audit | Google Business Profile NAP/hours/rating audit | covered by the SEO grader GBP module (key now set) | `jobs/local-seo-gbp-grader/reports/2026-12-29/report.md` |
| `SEO grader` | local-seo-gbp-grader | 0–100 score: GBP, website, competitors, keywords, AEO, reviews + prioritized fixes · Markmap HTML on request | `python3 jobs/local-seo-gbp-grader/grader.py --config jobs/local-seo-gbp-grader/locations.json --out jobs/local-seo-gbp-grader/reports --html-cache /home/hermes/workspace/htmlcache` | `jobs/local-seo-gbp-grader/reports/2026-12-29/report.md` |
| `Vercel logs` | vercel-mcp-logs | Daily Vercel runtime errors/logs + failed deployments via Vercel MCP | Vercel MCP (no script) | `jobs/vercel-mcp-logs/reports/2026-12-30/report.md` |
| `Email DNS` | domain-email-auth | SPF · DKIM · DMARC · MX + Spamhaus DBL check via DNS-over-HTTPS · score + actions | `python3 jobs/domain-email-auth/check.py --config jobs/domain-email-auth/config.json --out jobs/domain-email-auth/reports` | `jobs/domain-email-auth/reports/2026-12-30/report.md` |

## Phrases I also understand

- `run all daily` — run the scripted jobs (AEO, products, Clarity) plus QA, log each, report paths.
- `menu` / `jobs` — print this menu.
- `/jobs` — Telegram/CLI quick command; prints the job index table from `jobs.json` + `runs.jsonl` (script: `scripts/list_jobs.py`).
- `token cost` — refresh `usage.json` with `python3 scripts/token_cost_report.py`.
- `weekly review` — Monday review: broke / fixed / noisy / merge / one decision.

## Rules

- Check `routines.csv` for run frequency. Daily jobs listed there: qa-website, aeo-website-check, product-daily-audit, clarity-daily-report, vercel-mcp-logs, domain-email-auth, workshops-courses.
- Nothing is scheduled in Hermes cron yet — these run when called.
- Never treat a 429 (Vercel checkpoint) as a pass or a 404 — use a real browser.
- Every run logs a row in `runs.jsonl` with its report path, then commits and pushes.
