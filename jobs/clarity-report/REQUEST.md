# REQUEST — Daily Microsoft Clarity report

## Goal
Pull the last 1–3 days of Microsoft Clarity data for happyhandspottery.ca and report:
traffic, low-traffic pages, dead clicks and the heatmap proxies (scroll depth, rage clicks).

## Scope (v1)
- Clarity Data Export API: `GET https://www.clarity.ms/export-data/api/v1/project-live-insights`
  with `numOfDays` 1–3; one call without a dimension (totals) and one with `dimension1=URL`.
- Traffic: sessions, bot sessions, distinct users, pages per session.
- Pages table: page views, sessions, dead clicks, rage clicks, scroll depth.
- Low-traffic pages: viewed pages with fewer than 5 sessions.
- Dead-click list with the page URL.
- Heatmap: the API exposes no heatmap images — link to the Clarity UI and report scroll
  depth / dead clicks / rage clicks as proxies.

Out of scope: session recordings, raw events, editing the site.

## Data source / env
- `CLARITY_API_TOKEN` in the env file (`~/.hermes/.env`) or the environment.
- Token from Clarity → Settings → Data Export → Generate new API token (project admin).
- Quota: 10 calls/day/project; this job uses 2.

## Output
- `jobs/clarity-report/reports/<date>/report.md` and `snapshot.json`.

## Never
- Treat a missing token or API error as zero traffic; never print the token.
