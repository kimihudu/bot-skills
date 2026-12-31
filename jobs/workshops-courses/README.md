# workshops-courses

Daily count and index of every workshop and course listed on both Happy Hands studio sites.

- `index.md` — living index: counts, price stats, daily history, full catalog per location
- `index.json` — same data, machine-readable (counts, price stats, history, catalog)
- `reports/<date>/report.md` — daily report (counts, price stats, changes vs previous run, past-dated listings)
- `reports/<date>/snapshot.json` — full normalised catalog for that day (diff base for tomorrow)
- `track.py` — parser / report / index builder (stdlib only)
- `capture.js` — in-page capture helper for the browser (Vercel checkpoint blocks plain HTTP)

## Run

```bash
# 1. Capture (real browser, see SKILL.md) -> raw.json
# 2. Parse + write report and index
python3 jobs/workshops-courses/track.py \
  --capture raw.json \
  --out jobs/workshops-courses/reports \
  --index jobs/workshops-courses/index.md \
  --index-json jobs/workshops-courses/index.json
```

`--date YYYY-MM-DD` overrides the run date (UTC by default).

## Notes

- Direct HTTP gets the Vercel Security Checkpoint (429), so capture runs in a real browser; product pages are fetched from inside the page (`fetch` same-origin) after the listing loads.
- Only the four listing pages are crawled:
  - `https://bra.happyhandspottery.ca/one-day-workshop-drawing-painting-pottery-for-all-ages-in-brampton`
  - `https://bra.happyhandspottery.ca/best-pottery-and-art-classes-in-brampton`
  - `https://vau.happyhandspottery.ca/one-day-workshop-drawing-painting-pottery-for-all-ages-in-vaughan`
  - `https://vau.happyhandspottery.ca/best-pottery-and-art-classes-in-vaughan`
- A listing is every unique `/product/` link on those pages. Audience is derived from the `Age:` line (min age < 16 = Kids).
- Prices use the sale price when a line-through regular price is present.
- Listings whose parsed start date is before the run date are listed under "Past-dated listings" in the report.
