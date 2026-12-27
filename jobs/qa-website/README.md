# QA website — report the bug

Job request: [REQUEST.md](REQUEST.md)
Skill: [SKILL.md](SKILL.md)
Last report: [reports/2026-12-27-qa-report.md](reports/2026-12-27-qa-report.md)

## Last run — 2026-12-27
- 56 internal links checked (29 Brampton, 27 Vaughan): all 200, no 404s.
- Images: none broken on the three homepages.
- 4 issues found:
  1. Vaughan uses Brampton URL slugs sitewide (`/brampton-studio-policy`, `/volunteer-brampton`, …).
  2. Vaughan homepage shows a Brampton photo.
  3. Vaughan policy page lists the Brampton email `info@`.
  4. Vaughan gift-card CTA lands on the Brampton gift-card URL.
- Not checked: deeper crawl, forms/booking/checkout, mobile layout, speed, accessibility.
- Note: direct non-browser requests hit a Vercel 429 checkpoint; the browser loaded pages 200.

## How to run
1. Open the three homepages in a real browser (status + title).
2. Collect same-origin links, fetch each, record HTTP status.
3. Check every `<img>` for a failed load.
4. Spot-check location copy (Vaughan slugs, photos, emails).
5. Write `jobs/qa-website/reports/<date>-qa-report.md`, commit and push.
