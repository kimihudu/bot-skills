# aeo-website-check
When:  daily, or on request — "check the website" for happyhandspottery.ca
Steps:
 1. Read locations.json for the two studios (NAP, URLs, queries, keywords).
 2. Try the run directly: python3 grader.py --config locations.json --out reports.
 3. If pages return 429 (Vercel checkpoint), capture the studio pages, robots.txt and llms.txt with a real browser into an HTML cache and rerun with --html-cache <dir>.
 4. Open reports/<date>/report.md and snapshot.json; check the scorecard and the Actions list.
 5. Log the run: python3 ../../scripts/log_run.py seo aeo-website-check done jobs/aeo-gbp-grader/reports/<date>/report.md
 6. Commit and push. The hosted graph reads runs.jsonl within 30 s.
Never: treat a 429 as a pass or a 404; estimate GBP, competitor or review data without the API key — write "Not checked"; edit the site.
Proof: report.md and snapshot.json exist and were opened; a runs.jsonl row with the report path.
