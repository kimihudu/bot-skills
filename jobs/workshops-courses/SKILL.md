# workshops-courses
When: daily, or on request — "workshops & courses", "count classes", "Workshops count"
Steps:
 1. Real browser (Vercel checkpoint blocks direct HTTP). For each origin, open the listing page and collect unique `/product/` links:
    - Brampton workshops: https://bra.happyhandspottery.ca/one-day-workshop-drawing-painting-pottery-for-all-ages-in-brampton
    - Brampton courses:  https://bra.happyhandspottery.ca/best-pottery-and-art-classes-in-brampton
    - Vaughan workshops: https://vau.happyhandspottery.ca/one-day-workshop-drawing-painting-pottery-for-all-ages-in-vaughan
    - Vaughan courses:  https://vau.happyhandspottery.ca/best-pottery-and-art-classes-in-vaughan
 2. On each origin, run capture.js in the page, call `hhCapture(links)`, poll `hhCapState()` until `finished` (eval timeout is 5s — never await), and collect results in chunks of 10. Save to scratch as
    `{"captured_at":"...","locations":{"brampton":{"workshops":[...],"courses":[...]},"vaughan":{"workshops":[...],"courses":[...]}}}`.
 3. Run:
    python3 jobs/workshops-courses/track.py --capture <raw.json> --out jobs/workshops-courses/reports --index jobs/workshops-courses/index.md --index-json jobs/workshops-courses/index.json
 4. Open reports/<date>/report.md and index.md; quote counts per location (workshops / courses), price stats, changes vs previous run, and any past-dated listings.
 5. Log the run: python3 scripts/log_run.py qa workshops-courses done jobs/workshops-courses/reports/<date>/report.md
 6. Commit and push; the hosted job board picks it up.
Never: change products, prices or site settings; treat a 429/checkpoint as an empty catalog; invent a price, date or count.
Proof: report.md + snapshot.json + index.md exist and were read, with counts per location quoted.
Notes:
 - Listing detail is in the product short description: `Age: 16+ | 1-Day workshop Sat | 04:00 PM – 6:00 PM Date: Jan 2nd, 2027`.
 - Price HTML: first span `.line-through` = regular, next span = sale; a single price span means no discount.
 - If a location or listing page returns no links, stop and report the blocker — do not write a 0-count report.
