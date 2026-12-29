# Local SEO & GBP Grader (v1)

PRD: [REQUEST.md](REQUEST.md) · Skill: [SKILL.md](SKILL.md)

Config-driven Python CLI that audits Downtown Brampton and Vaughan VMC and writes a
0–100 Online Health Score with a prioritized fix list.

## Run

```bash
python3 grader.py --config locations.json --out reports
python3 grader.py --config locations.json --out reports --html-cache /path/to/cache
```

Flags: `--no-places`, `--no-psi`, `--html-cache DIR` (browser-captured `index.json` + `files/`).
Output: `reports/<date>/report.md` + `reports/<date>/snapshot.json` (month-over-month diff
appears automatically on the next run under `## Change since <date>`).

Optional on request: `reports/<date>/fix-map.html` — a standalone Markmap mindmap
(https://markmap.js.org) of the fixes by priority and exact paths.

## Modules (100 pts)

| Module | Max | What it checks |
|---|---|---|
| gbp | 30 | NAP (name, address, phone, site), categories, hours, photos, reviews present |
| website | 25 | HTTPS, viewport, title, meta description, single H1, alt text, broken links, LocalBusiness/Course/Event JSON-LD, booking CTA, PSI LCP/CLS/TBT |
| competitors | 20 | top-5 Places results per query: studio rank, rating and review count vs best |
| keywords | 15 | 6 terms × (title/H1 +1, body +0.5, dedicated landing page +1) |
| aeo | 15 | robots.txt allows AI crawlers (GPTBot, ClaudeBot, PerplexityBot, Google-Extended), llms.txt, FAQPage/HowTo JSON-LD, question headings, sameAs, dateModified |
| reviews | 10 | rating ≥ 4.5, count ≥ 100, review velocity (from returned reviews), review text + themes |

PRD modules total 100; the AEO extension adds 15 → 115 available points. The Online Health
Score is normalised to /100 over whatever was measured.

## Env

- `GOOGLE_MAPS_API_KEY` — Places API (New) + PageSpeed Insights. Read from the environment,
  then `~/.hermes/.env`, then `~/.hermes/bot-skills/.env`. Without it, gbp / competitors /
  reviews and Core Web Vitals are reported **Not checked** (never estimated).

## Not available via Places API (New)

GBP holiday hours, GBP posts and product cards, GBP services list are not exposed by the API —
the report marks them "not checked" instead of guessing.

## Current limits

- Direct HTTP to the studio sites returns 429 (Vercel checkpoint); use `--html-cache`.
- 429s are "unchecked", never broken links.
- Landing-page checks only see pages actually crawled (12 per studio by default).
- PageSpeed Insights API is enabled on the key. **Vaughan** scores LCP/CLS/TBT/desktop, but
  **Brampton** returns `FAILED_DOCUMENT_REQUEST` because Vercel's Security Checkpoint returns
  HTTP 429 to Lighthouse (same block that hits our plain HTTP crawler; Googlebot may hit it too).
  Fix on Vercel: turn off Attack Challenge / Bot Protection for the studio domains or add a
  bypass rule for Lighthouse + known bots.
- Places API returned no `photos` / `reviews` arrays (checked on several places incl. CN Tower) —
  photo count and review-text/velocity checks are skipped and listed as not checked.
