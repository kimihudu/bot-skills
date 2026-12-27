# PRD: Happy Hands AEO & GBP Grader (v1)

## 1. Objective
Build an internal tool that audits Downtown Brampton (bra.happyhandspottery.ca) and Vaughan VMC (vau.happyhandspottery.ca) across Google Business Profile, website answer-engine readiness (AEO), reviews and local competitors, producing a 0–100 Online Health Score and a prioritized fix list.

## 2. Target Users & Scope
- Users: Studio owner / marketing team; runs daily (see `routines.csv`).
- In scope (v1): Brampton & Vaughan, public site crawl, robots.txt / llms.txt, Google Places & PageSpeed APIs, Markdown + JSON report output.
- Out of scope (v1): auto-editing GBP or the site, paid ads, social media posting.

## 3. Core Modules & Scoring (100 Points Total)

1. Google Business Profile Health (30 pts)
   - NAP consistency (Name, Address, Phone, Website URL match between site and Google).
   - Categories set (primary + relevant secondary categories).
   - Hours & upcoming holiday hours populated.
   - Photo count & recency; active GBP Posts & Product cards.
2. Website & Technical (25 pts)
   - HTTPS/SSL, mobile usability, and Core Web Vitals (LCP, CLS, INP via PageSpeed Insights API).
   - Title tags, meta descriptions, single H1, alt text, and broken links (4xx/5xx) on key pages.
   - Structured data (LocalBusiness, Course, Event JSON-LD).
   - Clear booking CTA above the fold.
3. Local Competitor Benchmark (20 pts)
   - Query Google Places API for target local keywords (e.g., pottery classes brampton, art classes brampton, pottery classes vaughan, paint night vaughan).
   - Compare top 5 local competitors on rating, review count, categories, and map rank.
4. Answer Engine Optimization — AEO (15 pts)
   - robots.txt allows the AI crawlers (GPTBot, ClaudeBot, PerplexityBot, Google-Extended).
   - `llms.txt` present at the site root.
   - FAQPage / HowTo structured data.
   - Question-style headings (H2/H3 ending in "?") with direct answers.
   - Entity consistency: sameAs links in JSON-LD, NAP consistent on the page.
   - Content freshness: dateModified / datePublished in JSON-LD or a visible updated date.
5. Reviews & Reputation (10 pts)
   - Average star rating, total review count, and monthly review velocity.
   - Keyword/theme extraction from recent reviews.

## 4. Data Sources
- Google Places API (New): Studio & competitor listings, ratings, reviews, categories, hours, photos.
- Google PageSpeed Insights API: Mobile/desktop performance & Core Web Vitals (free tier).
- Site Crawler (HTML cache captured by a browser, or plain fetch): on-page SEO, schema, broken links, AEO signals.
- `robots.txt` and `llms.txt` at each studio root.
- Config file (`locations.json`): studio NAP, URLs, target queries, keywords, and module weights.

## 5. Outputs
- Summary Scorecard: Overall 0–100 score + per-module sub-scores for Brampton and Vaughan.
- Prioritized Action List: fixes ranked by impact (High / Medium / Low) with exact page/field to update.
- Competitor Table: side-by-side comparison vs. top 5 local competitors per keyword.
- Formats: clean Markdown report + JSON snapshot (for month-over-month diffing).

## 6. Architecture & Milestones
- Stack: Python CLI + JSON history store; optional simple web dashboard later.
- Phase 1 (MVP): config-driven CLI that scans both websites + Google Places + PageSpeed and outputs the scored Markdown/JSON report; runs daily.
- Phase 2: month-over-month score tracking and automated daily run.
- Phase 3: simple web UI to run on-demand scans for any studio or competitor URL.
