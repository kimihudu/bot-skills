# Bot skills
| Skill | Used by | What it does |
|---|---|---|
| harness-loop | default | Auto hill-climbing loop that rewrites the callout router harness from failure logs against a held-out exam |
| qa-website | qa | Crawl homepages, check links/images, flag location copy bugs |
| aeo-website-check | seo | Daily AEO + GBP scorecard for both studio sites |
| product-daily-audit | qa | Daily product price + product info audit on both shops |
| clarity-daily-report | qa | Daily Clarity traffic, dead clicks, low-traffic pages |
| gmb-daily-audit | seo | Daily Google Business Profile audit (needs Google API key) |
| daily-trend-research | default | Daily trend report with social, product and service ideas |
| vercel-mcp-logs | seo | Daily Vercel runtime errors/logs + failed deployments via Vercel MCP |
| domain-email-auth | qa | SPF, DKIM, DMARC, MX + Spamhaus DBL check via DNS-over-HTTPS (score + actions) |
| workshops-courses | qa | Daily count + price stats of every workshop and course on both studio sites; living index + report |
| gitlab-agent-workflow-kit | all | GitLab/GitHub agent workflow kit: rules, templates, traceability blocks, CI exit codes, tokens, protection |
| brainmaxxing | all | Markdown brain vault + reflect/meditate/ruminate/plan/review/brain skills (adapted from poteto/brainmaxxing) |

Callout menu: see [JOBS.md](JOBS.md) — say `Workshops count`, `QA site`, `AEO check`, `Check products`, `Clarity report`, `Trends`, or `GBP check` in chat.

## Reports

- `2026-12-27-pottery-art-trends.md` — daily trend research (pottery/art)
- `jobs/qa-website/reports/2026-12-27-qa-report.md` — website QA pass
- `jobs/aeo-gbp-grader/reports/2026-12-27/report.md` — AEO & GBP scorecard

## Jobs

- `jobs/aeo-gbp-grader/` — AEO & GBP Grader (PRD, skill, CLI, reports)
- `jobs/local-seo-gbp-grader/` — Local SEO, GBP & AEO Grader: GBP 30 / website 25 / competitors 20 / keywords 15 / AEO 15 / reviews 10 (CLI, reports, month-over-month diff)
- `jobs/product-audit/` — daily product pricing + product info audit (CLI, reports)
- `jobs/clarity-report/` — daily Microsoft Clarity report: traffic, dead clicks, low-traffic pages (CLI, reports)
- `jobs/gmb-audit/` — daily GMB profile audit (request + skill; needs Google API key)
- `jobs/qa-website/` — QA website, report the bug (request, skill, reports)
- `jobs/vercel-mcp-logs/` — daily Vercel MCP runtime errors/logs + deployment check (skill, reports)
- `jobs/domain-email-auth/` — SPF · DKIM · DMARC · MX domain email check via DNS-over-HTTPS (request, skill, CLI, reports)
- `jobs/workshops-courses/` — daily workshop + course count/price index per location (`index.md`, `index.json`, `reports/<date>/`), browser capture + `track.py`
- `jobs/harness-loop/` — automated loop-written harness: 3B editor proposes 8 edits/round from failure logs, frozen exec model scores each on a held-out 39-item exam, best promoted; rewrites `harness/router.md` (CLI, reports)

## Usage

`scripts/token_cost_report.py` reads the Hermes state DB and writes `usage.json` (today + last 7 days, tokens and estimated USD) for the graph header.
