# qa-website
When:  on request, or weekly — "QA happyhandspottery.ca"
Steps:
 1. Open each homepage (main, Brampton, Vaughan) in a real browser; record status and title.
 2. Collect same-origin links, fetch each, record the HTTP status; list anything 4xx/5xx.
 3. Check every <img> for a failed load (complete && naturalWidth === 0).
 4. Spot-check location content: Vaughan URLs should not carry "brampton" slugs; photos and emails should match the studio.
 5. Write the report to jobs/qa-website/reports/<date>-qa-report.md and list every issue with its exact URL.
Never: treat a 429 / Vercel security checkpoint as a pass or a 404; submit forms or change site settings; edit the site.
Proof: report file with link count, statuses, image result, and every issue with the exact URL.
