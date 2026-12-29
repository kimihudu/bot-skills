# PRD: Happy Hands Local SEO & GBP Grader (v1)

## 1. Objective
Build an internal tool that audits Downtown Brampton (bra.happyhandspottery.ca) and Vaughan VMC (vau.happyhandspottery.ca) across Google Business Profile, website SEO, reviews, and local competitors, producing a 0–100 Online Health Score and a prioritized fix list.

## 2. Target Users & Scope
- Users: Studio owner / marketing team (plus automated monthly runs).
- In scope (v1): Brampton & Vaughan locations, public website crawl, Google Places & PageSpeed APIs, Markdown + JSON report output.
- Out of scope (v1): Auto-editing GBP or WordPress, paid ads, social media posting.

## 3. Core Modules & Scoring (100 Points Total)

1. Google Business Profile Health (30 pts)
   - NAP consistency (Name, Address, Phone, Website URL match between site and Google).
   - Categories set (primary + relevant secondary categories).
   - Hours & upcoming holiday hours populated.
   - Photo count & recency; active GBP Posts & Product cards.
2. Website & Technical SEO (25 pts)
   - HTTPS/SSL, mobile usability, and Core Web Vitals (LCP, CLS, INP via PageSpeed Insights API).
   - Title tags, meta descriptions, single H1, alt text, and broken links (4xx/5xx) on key pages.
   - Local structured data (LocalBusiness, Course, Event JSON-LD schema).
   - Clear booking CTA above the fold.
3. Local Competitor Benchmark (20 pts)
   - Query Google Places API for target local keywords (e.g., pottery classes brampton, art classes brampton, pottery classes vaughan, paint night vaughan).
   - Compare top 5 local competitors on rating, review count, categories, and map rank.
4. Keyword & Content Gaps (15 pts)
   - Check whether high-intent local terms (pottery, watercolour, kids art, date night, team building, gift cards) appear in page titles, H1s, body copy, and GBP services.
   - Flag missing dedicated landing pages.
5. Reviews & Reputation (10 pts)
   - Average star rating, total review count, and monthly review velocity.
   - Keyword/theme extraction from recent reviews.

## 4. Data Sources
- Google Places API (New): Studio & competitor listings, ratings, reviews, categories, hours, photos.
- Google PageSpeed Insights API: Mobile/desktop performance & Core Web Vitals (free tier).
- Site Crawler (Playwright / BeautifulSoup / Cheerio): On-page SEO, schema, broken links, keyword coverage.
- Config file (`locations.json`): Studio NAP, URLs, target keywords, and competitor queries.

## 5. Outputs
- Summary Scorecard: Overall 0–100 score + per-module sub-scores for Brampton and Vaughan.
- Prioritized Action List: Fixes ranked by impact (High / Medium / Low) with exact page/field to update.
- Competitor Table: Side-by-side comparison vs. top 5 local competitors per keyword.
- Formats: Clean Markdown report (for chat/GitLab) + JSON snapshot (for month-over-month diffing).
- Optional on request: standalone HTML Markmap mindmap (https://markmap.js.org) grouping fixes by priority and exact page paths.

## 6. Architecture & Milestones
- Stack: Python (or Node.js/TypeScript) CLI + JSON history store; optional simple web dashboard later.
- Phase 1 (MVP): Config-driven CLI that scans both websites + Google Places + PageSpeed and outputs the scored Markdown/JSON report.
- Phase 2: Month-over-month score tracking & automated monthly run alongside your GBP traffic report.
- Phase 3: Simple web UI to run on-demand scans for any studio or competitor URL.
