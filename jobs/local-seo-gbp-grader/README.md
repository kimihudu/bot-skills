# Local SEO & GBP Grader (v1)

Phase 1 MVP. The request/PRD is in [REQUEST.md](REQUEST.md).

## Run

```bash
python3 grader.py --config locations.json --out reports
```

Options:
- `--html-cache DIR` — parse a browser-captured HTML cache (`index.json` + `files/`) instead of fetching over HTTP.
- `--no-places` — skip Google Places even if a key is set.
- `--no-psi` — skip PageSpeed Insights.

Output goes to `reports/<date>/report.md` and `reports/<date>/snapshot.json`.

## Config

`locations.json` holds the two studios (NAP, URL, queries, keyword list), crawl limits,
the env var name for the Google key and the module weights (30/25/20/15/10).

## Environment

- `GOOGLE_MAPS_API_KEY` — enables Google Business Profile, competitor benchmark, reviews
  and PageSpeed Insights. Without it those modules are reported as **Not checked**.

## Current limits (2026-12-27)

- Direct HTTP requests to `happyhandspottery.ca` return **429** (Vercel security checkpoint)
  from this server, so a plain crawl is blocked. The run in `reports/2026-12-27/` used
  `--html-cache` with HTML captured by a real browser (20 pages, both studios).
- 429s are treated as "unchecked", never as broken links.
- Link checks are partial when the site blocks requests: the report shows how many
  links could not be checked.
- GBP, competitor and review modules need the Google API key; they are not estimated.
