# AEO & GBP Grader (v1)

Phase 1 MVP — audits both studios for Google Business Profile, technical SEO and
**Answer Engine Optimization (AEO)**: AI-crawler access, llms.txt, FAQ/HowTo schema,
question headings, entity consistency and freshness. PRD: [REQUEST.md](REQUEST.md).
Run procedure: [SKILL.md](SKILL.md).

## Run

```bash
python3 grader.py --config locations.json --out reports
python3 grader.py --config locations.json --out reports --html-cache /path/to/cache
```

Options:
- `--html-cache DIR` — parse a browser-captured HTML cache (`index.json` + `files/`) instead of fetching over HTTP; include `robots.txt` / `llms.txt` captures in the same index.
- `--no-places` — skip Google Places even if a key is set.
- `--no-psi` — skip PageSpeed Insights.

Output: `reports/<date>/report.md` and `reports/<date>/snapshot.json`.

## Environment

- `GOOGLE_MAPS_API_KEY` — enables Google Business Profile, competitor benchmark, reviews and PageSpeed. Without it those modules are reported as **Not checked**.

## Current limits (2026-12-27)

- Direct HTTP requests to `happyhandspottery.ca` return **429** (Vercel security checkpoint) from this server, including `robots.txt` and `llms.txt`. A plain crawl is blocked; the run in `reports/2026-12-27/` used `--html-cache` with HTML captured by a real browser.
- 429s are treated as "unchecked", never as broken links or failed checks.
- Link checks are partial when the site blocks requests; the report says how many were unchecked.
- GBP, competitor and review modules need the Google API key; they are not estimated.

## Daily run

Registered in `../../routines.csv` as `aeo-website-check`, 1 run/day. Follow
[SKILL.md](SKILL.md): capture (if blocked) → run → read the report → log the run with
`scripts/log_run.py` → commit + push.
