# product-daily-audit
When:  daily, or on request — "check the products" for happyhandspottery.ca
Steps:
 1. Capture product pages with a real browser into an HTML cache when the site returns 429 (include /product/ links from both studio homepages).
 2. Run: python3 jobs/product-audit/audit.py --config jobs/aeo-gbp-grader/locations.json --out jobs/product-audit/reports --html-cache <dir>
 3. Open reports/<date>/report.md and snapshot.json; note flags and price changes.
 4. Log the run: python3 scripts/log_run.py qa product-daily-audit done jobs/product-audit/reports/<date>/report.md
 5. Commit and push; the hosted graph picks it up.
Never: change prices or product data; treat 429 as a pass; invent a price when none is shown.
Proof: report.md + snapshot.json exist and were opened, with product URLs in every flag.
