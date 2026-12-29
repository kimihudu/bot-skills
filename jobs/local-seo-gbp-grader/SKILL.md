# local-seo-gbp-grader
When:  monthly (PRD), or on request — "run the local SEO grader" / "score the studios" / "return HTML report" / "markmap"
Steps:
 1. Read locations.json (NAP, URLs, queries, keywords, scoring weights incl. aeo).
 2. Run: python3 jobs/local-seo-gbp-grader/grader.py --config jobs/local-seo-gbp-grader/locations.json --out jobs/local-seo-gbp-grader/reports
 3. If the crawl returns 429 (Vercel checkpoint), capture the studio pages with a real browser into an HTML cache and rerun with --html-cache <dir>.
 4. Open reports/<date>/report.md + snapshot.json: check the scorecard, the Actions list (High/Medium/Low), the competitor table and the change-since-previous line.
 5. When the user requests HTML / markmap: create reports/<date>/fix-map.html — a standalone Markmap page (https://markmap.js.org) built from the report's Actions, with branches for P0/P1/P2, exact page paths, known 404s and sitemap/robots issues. Open it in a browser and verify the nodes render. Return both report.md and fix-map.html.
 6. Log the run: python3 scripts/log_run.py seo local-seo-gbp-grader done jobs/local-seo-gbp-grader/reports/<date>/report.md
 7. Commit and push.
Never: treat 429 as a pass or a 404; estimate GBP, competitor or review data without GOOGLE_MAPS_API_KEY — write "Not checked"; edit the site.
Pitfalls: the key loads from ~/.hermes/.env; PSI/Lighthouse is blocked on Brampton by the Vercel Security Checkpoint (429) → FAILED_DOCUMENT_REQUEST, report "not checked"; Places API (New) returns no photos/reviews arrays — leave those checks out, don't score 0.
Proof: report.md + snapshot.json exist and were opened; when requested, fix-map.html exists and was opened; a runs.jsonl row with the report path.
