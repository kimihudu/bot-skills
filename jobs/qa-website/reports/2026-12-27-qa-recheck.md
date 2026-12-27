# QA Re-check — happyhandspottery.ca

**Run:** 27 December 2026, 20:46 UTC (re-run of the daily `qa-website` job)
**Scope:** all three homepages; every internal link on Brampton and Vaughan; image loads on all three.
**Not crawled:** pages beyond the homepages; forms, booking, checkout, mobile layout, speed, accessibility.

## Result

- **Links checked:** 69 (32 Brampton, 37 Vaughan). **All returned 200. No 404s or 5xx.**
- **Images:** main 1, Brampton 20, Vaughan 14 — all loaded, 0 broken. (Two images per studio are lazy-loaded and only load on scroll; earlier "failed" flags were lazy-load false positives.)
- **Titles:** all three homepages carry the expected titles.
  - Main: "🐴 Pottery & Art Studios in Brampton & Vaughan | Happy Hands Studio"
  - Brampton: "🐴 Pottery & Art Classes in Downtown Brampton | Happy Hands Studio"
  - Vaughan: "Pottery & Art Classes in Vaughan (VMC) | Happy Hands Studio"
- **Main site** (`happyhandspottery.ca`) is a landing page: 12 anchors total, 5 outbound (Brampton, Vaughan, Instagram, YouTube, Facebook) and 2 mailto addresses (`info@`, `vau.info@`); no same-origin links. Not a bug, just noting scope.

## Bugs / issues still present (unchanged from the earlier 2026-12-27 report)

1. **Vaughan site uses Brampton URL slugs sitewide** (medium). All 15 Brampton-slug links on `vau.happyhandspottery.ca` return 200 but name Brampton:
   `/best-pottery-and-art-classes-in-brampton` (with `?tab=` variants), `/events-party-booking-brampton` (`#private`, `#birthday`), `/best-art-pottery-events-in-brampton`, `/one-day-workshop-drawing-painting-pottery-for-all-ages-in-brampton`, `/team-building-events-brampton`, `/volunteer-brampton`, `/art-pottery-giftcard-happy-hands-studio-brampton`, `/brampton-studio-policy`.
2. **Vaughan homepage shows a Brampton photo** (medium). Image `cms.happyhandspottery.ca/wp-content/uploads/2024/02/happy-hands-studio-brampton-rent-a-pottery-wheel.jpg` is served on the Vaughan home with alt text "Pottery wheel at Happy Hands studio in Vaughan".
3. **Vaughan policy page gives the Brampton email** (low–medium). `vau.happyhandspottery.ca/brampton-studio-policy` contains `info@happyhandspottery.ca` as well as `vau.info@happyhandspottery.ca`.
4. **Vaughan gift-card link lands on a Brampton slug** (low). `/art-pottery-giftcard-happy-hands-studio-brampton` — page title is correctly Vaughan ("E-Gift Cards - Happy Hands Pottery & Art Studio Vaughan").

## Not checked

- Deeper crawl (only links reachable from the homepages).
- Forms, booking, checkout, mobile layout, speed, accessibility.
- Direct non-browser requests can hit the Vercel 429 checkpoint, so this run used a real browser for loads and same-origin fetch for link statuses.
