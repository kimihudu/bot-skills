# REQUEST — Daily GMB profile audit (ready for API key)

## Goal
Daily check of each studio's Google Business Profile against the website NAP: name, address,
phone, website URL, categories, hours (incl. holiday hours), photos, posts, Q&A, services.

## Status
Blocked on `GOOGLE_MAPS_API_KEY` (Places API New). Until the key is set, say **Not checked** —
never estimate.

## Scope (v1, read-only)
- Places API (New) `searchText` for the studio, compare NAP with `locations.json`.
- Categories: primary + secondary count.
- Hours: `regularOpeningHours.weekdayDescriptions`.
- Photos present; rating and review count (feeds the reviews module of the grader).
- Business Profile API (OAuth) for posts/Q&A — separate approval, later.

## Output
- `jobs/gmb-audit/reports/<date>/report.md` — NAP diff, categories, hours, photos, rating.
- `jobs/gmb-audit/reports/<date>/snapshot.json`.

## Never
- Post, reply or edit the profile; treat missing API access as a pass.
