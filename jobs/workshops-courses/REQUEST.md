# Request — workshops & courses daily count

## Goal
Count every workshop and course listed for each studio location (Brampton, Vaughan) on happyhandspottery.ca and keep one living index plus a daily report.

## Deliverables
- `jobs/workshops-courses/index.md` — living index (counts, price stats, daily history, full catalog)
- `jobs/workshops-courses/index.json` — machine-readable index
- `jobs/workshops-courses/reports/<date>/report.md` + `snapshot.json` — daily report and diff base

## Scope
- Sources: the 4 studio listing pages (Brampton/Vaughan × one-day workshop/courses)
- Fields: name, url, location, type, audience/age, schedule, dates, price, regular price, discount
- Metrics: counts per location/type, kids/adult split, price min/median/mean/max/sum, catalog value, changes vs previous run

## Done when
- `report.md` and `index.md` exist with counts for both locations and a catalog row per listing
- Changes section present (first run = baseline)
- Run logged to `runs.jsonl` and pushed

## Never
- Change prices, products, or site settings; treat a 429/checkpoint as an empty catalog; invent a price or date.
