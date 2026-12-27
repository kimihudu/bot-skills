# REQUEST — QA website, report the bug

## Goal
Check happyhandspottery.ca — main, Downtown Brampton (bra.) and Vaughan VMC (vau.) — for
broken pages, 404s, broken links, failed images and location copy mistakes. Report every
bug with its exact URL and a severity, and say what was not checked.

## Scope (v1)
- The three homepages and every internal link reachable from them.
- HTTP status for each link; failed image loads on the homepages.
- Location copy: Vaughan URLs, photos and emails must not say "Brampton".
- Shop block: confirm products actually render (the block says "Loading products…" on a plain fetch).

Out of scope: forms and checkout submission, mobile layout, page speed, accessibility.

## Output
- `jobs/qa-website/reports/<date>-qa-report.md`: links checked, status counts, image result, each bug with exact
  URL and severity, and a "what was not checked" section.
- Commit and push to bot-skills.

## Definition of done
- Report file exists and was opened; link count and statuses are in it.
- Every issue names the exact URL.
- "Not checked" is written with the reason.

## Never
- Treat a 429 / Vercel security checkpoint as a pass or as a 404.
- Submit forms, change site settings, or edit the site.

## How it runs
- Skill: `jobs/qa-website/SKILL.md`
- Last report: `jobs/qa-website/reports/2026-12-27-qa-report.md`
