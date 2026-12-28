# Local SEO & GBP Grader — 2026-12-28

Config: `locations.json` · Places/PSI key: present

## Scorecard

| Location | Score |
|---|---|
| Downtown Brampton | 84.3 / 100 |
| Vaughan VMC | 74.3 / 100 |

---

## Downtown Brampton

**Online Health Score: 84.3 / 100** (measured on 105 of 115 points)

| Module | Score | Max | Measured |
|---|---|---|---|
| gbp | 30 | 30 | 28/30 |
| website | 21 | 25 | 25/25 |
| competitors | 18 | 20 | 15/20 |
| keywords | 8 | 15 | 15/15 |
| aeo | 11 | 15 | 15/15 |
| reviews | 10 | 10 | 7/10 |

Not checked:
- website — PageSpeed mobile: HTTP 400: Lighthouse returned error: FAILED_DOCUMENT_REQUEST. Lighthouse was unable to reliably load the page you requested. Make sure you are testing the correct URL and that the server is properly responding to all req
- website — PageSpeed desktop: HTTP 403: Permission denied on the service.
- keywords — GBP services list not checked (Places API (New) does not expose GBP services)
- keywords — landing-page evidence covers 12 crawled pages only
- gbp — holiday hours, GBP posts and product cards not checked (Places API (New) does not expose them)
- gbp — photo count not checked: Places API returned no photos for this place
- reviews — review text/velocity not checked: Places API returned no reviews for this place

### Checks

- [x] (website) HTTPS on every fetched page
- [x] (website) Mobile viewport meta — width=device-width, initial-scale=1
- [x] (website) Homepage title tag (10–70 chars) — 65 chars: 🐴 Pottery & Art Classes in Downtown Brampton | Happy Hands Studio
- [x] (website) Meta description (50–160 chars) — 160 chars
- [x] (website) Exactly one H1 on the homepage — 1 H1: ['Happy Hands Pottery — pottery and art classes in Brampton']
- [x] (website) Images carry alt text (≥90%) — 174/176 images with alt
- [x] (website) No broken links on crawled pages — none (47 unchecked — 429/errors)
- [x] (website) LocalBusiness JSON-LD — Answer, ArtGallery, FAQPage, LocalBusiness, OpeningHoursSpecification, PostalAddress, Question, WebSite
- [ ] (website) Course JSON-LD
- [ ] (website) Event JSON-LD
- [x] (website) Booking CTA present
- [x] (keywords) 'pottery' in a page title or H1
- [x] (keywords) 'pottery' in body copy
- [x] (keywords) Dedicated landing page for 'pottery'
- [ ] (keywords) 'watercolour' in a page title or H1
- [x] (keywords) 'watercolour' in body copy
- [ ] (keywords) Dedicated landing page for 'watercolour'
- [x] (keywords) 'kids art' in a page title or H1
- [x] (keywords) 'kids art' in body copy
- [ ] (keywords) Dedicated landing page for 'kids art'
- [ ] (keywords) 'date night' in a page title or H1
- [x] (keywords) 'date night' in body copy
- [ ] (keywords) Dedicated landing page for 'date night'
- [x] (keywords) 'team building' in a page title or H1
- [x] (keywords) 'team building' in body copy
- [x] (keywords) Dedicated landing page for 'team building'
- [ ] (keywords) 'gift cards' in a page title or H1
- [x] (keywords) 'gift cards' in body copy
- [ ] (keywords) Dedicated landing page for 'gift cards'
- [x] (aeo) robots.txt allows AI crawlers — all allowed
- [ ] (aeo) llms.txt present at site root — 404
- [x] (aeo) FAQPage / HowTo JSON-LD — FAQPage
- [x] (aeo) Question-style H2/H3 headings (≥2) — 4 question headings: ['Have a question?', 'Why Choose Happy Hands Pottery and Art Studio?']
- [x] (aeo) sameAs links in JSON-LD
- [ ] (aeo) dateModified / datePublished in JSON-LD
- [x] (gbp) Studio found in Google Places — Happy Hands Pottery & Art Studio – Downtown Brampton
- [x] (gbp) Name matches NAP
- [x] (gbp) Phone matches NAP — (647) 482-4358 vs 647-482-4358
- [x] (gbp) Address matches NAP — 57 Mill St N #303, Brampton, ON L6X 1S9, Canada
- [x] (gbp) Website URL matches NAP — https://bra.happyhandspottery.ca/
- [x] (gbp) Primary + secondary categories set — educational_institution · 5 types
- [x] (gbp) Opening hours populated
- [x] (gbp) Reviews present on GBP
- [x] (competitors) 'pottery classes brampton' in top 5 — studio rank 1
- [x] (competitors) 'pottery classes brampton' — rating vs top-5 best — ours 4.9 vs best 5
- [ ] (competitors) 'pottery classes brampton' — review count vs top-5 best — ours 115 vs best 392
- [x] (competitors) 'art classes brampton' in top 5 — studio rank 4
- [x] (competitors) 'art classes brampton' — rating vs top-5 best — ours 4.9 vs best 4.9
- [ ] (competitors) 'art classes brampton' — review count vs top-5 best — ours 115 vs best 392
- [x] (competitors) 'paint night brampton' in top 5 — studio rank 5
- [x] (competitors) 'paint night brampton' — rating vs top-5 best — ours 4.9 vs best 4.9
- [ ] (competitors) 'paint night brampton' — review count vs top-5 best — ours 115 vs best 392
- [x] (reviews) Average rating ≥ 4.5 — 4.9 (115 reviews)
- [x] (reviews) Review count ≥ 100 — 115 reviews

### Actions

- **High** — Dedicated landing page for 'watercolour'. Create a dedicated landing page whose URL names 'watercolour'
- **High** — Dedicated landing page for 'kids art'. Create a dedicated landing page whose URL names 'kids art'
- **High** — Dedicated landing page for 'date night'. Create a dedicated landing page whose URL names 'date night'
- **High** — Dedicated landing page for 'gift cards'. Create a dedicated landing page whose URL names 'gift cards'
- **Medium** — Course JSON-LD. Add Course schema to workshop/class pages
- **Medium** — Event JSON-LD. Add Event schema to event pages
- **Medium** — 'watercolour' in a page title or H1. Work 'watercolour' into a page title or H1
- **Medium** — 'date night' in a page title or H1. Work 'date night' into a page title or H1
- **Medium** — 'gift cards' in a page title or H1. Work 'gift cards' into a page title or H1
- **Medium** — llms.txt present at site root. Publish /llms.txt describing the studio and key pages
- **Medium** — 'pottery classes brampton' — review count vs top-5 best.
- **Medium** — 'art classes brampton' — review count vs top-5 best.
- **Medium** — 'paint night brampton' — review count vs top-5 best.
- **Low** — dateModified / datePublished in JSON-LD. Add dateModified/datePublished to the structured data

### Competitor table — Downtown Brampton

| Query | Rank | Name | Rating | Reviews | Categories |
|---|---|---|---|---|---|
| pottery classes brampton | 1 | Happy Hands Pottery & Art Studio – Downtown Brampton | 4.9 | 115 | educational_institution, art_studio, service, point_of_interest |
| pottery classes brampton | 2 | Crock A Doodle Brampton-West | 4.8 | 392 | art_studio, point_of_interest, store, establishment |
| pottery classes brampton | 3 | The Pottery Hut | 4.8 | 242 | educational_institution, childrens_camp, event_venue, service |
| pottery classes brampton | 4 | Happy Hands Pottery Vaughan Metropolitan Centre | 5 | 9 | educational_institution, art_studio, service, point_of_interest |
| pottery classes brampton | 5 | Visual Arts Brampton | 4.6 | 88 | non_profit_organization, association_or_organization, point_of_interest, establishment |
| art classes brampton | 1 | Visual Arts Brampton | 4.6 | 88 | non_profit_organization, association_or_organization, point_of_interest, establishment |
| art classes brampton | 2 | MAGIC FINGERS ART STUDIOS | 4.9 | 54 | educational_institution, service, point_of_interest, establishment |
| art classes brampton | 3 | Crock A Doodle Brampton-West | 4.8 | 392 | art_studio, store, point_of_interest, establishment |
| art classes brampton | 4 | Happy Hands Pottery & Art Studio – Downtown Brampton | 4.9 | 115 | educational_institution, art_studio, service, point_of_interest |
| art classes brampton | 5 | Catch The Moments | 4.7 | 16 | educational_institution, art_studio, service, point_of_interest |
| paint night brampton | 1 | Crock A Doodle Brampton-West | 4.8 | 392 | art_studio, store, point_of_interest, establishment |
| paint night brampton | 2 | Visual Arts Brampton | 4.6 | 88 | non_profit_organization, association_or_organization, point_of_interest, establishment |
| paint night brampton | 3 | The Canvas Creative Studio | 4.9 | 34 | event_venue, point_of_interest, establishment |
| paint night brampton | 4 | MAGIC FINGERS ART STUDIOS | 4.9 | 54 | educational_institution, service, point_of_interest, establishment |
| paint night brampton | 5 | Happy Hands Pottery & Art Studio – Downtown Brampton | 4.9 | 115 | educational_institution, art_studio, service, point_of_interest |

**Reviews — Downtown Brampton**: 4.9 rating · 115 reviews · ~n/a new/month (from returned reviews) · themes: n/a

---

## Vaughan VMC

**Online Health Score: 74.3 / 100** (measured on 105 of 115 points)

| Module | Score | Max | Measured |
|---|---|---|---|
| gbp | 30 | 30 | 28/30 |
| website | 20 | 25 | 30/25 |
| competitors | 9 | 20 | 10/20 |
| keywords | 6.5 | 15 | 15/15 |
| aeo | 11 | 15 | 15/15 |
| reviews | 5.7 | 10 | 7/10 |

Not checked:
- keywords — GBP services list not checked (Places API (New) does not expose GBP services)
- keywords — landing-page evidence covers 10 crawled pages only
- gbp — holiday hours, GBP posts and product cards not checked (Places API (New) does not expose them)
- gbp — photo count not checked: Places API returned no photos for this place
- reviews — review text/velocity not checked: Places API returned no reviews for this place

### Checks

- [x] (website) HTTPS on every fetched page
- [x] (website) Mobile viewport meta — width=device-width, initial-scale=1
- [x] (website) Homepage title tag (10–70 chars) — 61 chars: 🐴 Pottery & Art Classes in Vaughan (VMC) | Happy Hands Studio
- [x] (website) Meta description (50–160 chars) — 152 chars
- [x] (website) Exactly one H1 on the homepage — 1 H1: ['Happy Hands Pottery — pottery and art classes in Vaughan']
- [x] (website) Images carry alt text (≥90%) — 119/123 images with alt
- [x] (website) No broken links on crawled pages — none (39 unchecked — 429/errors)
- [x] (website) LocalBusiness JSON-LD — Answer, ArtGallery, FAQPage, LocalBusiness, OpeningHoursSpecification, PostalAddress, Question, WebSite
- [ ] (website) Course JSON-LD
- [ ] (website) Event JSON-LD
- [x] (website) Booking CTA present
- [ ] (website) LCP < 2.5 s (mobile lab) — LCP 5626.025073124247 ms
- [x] (website) CLS < 0.1 (mobile lab) — CLS 0.004618798019052192
- [x] (website) TBT proxy for INP < 200 ms — TBT 40 ms
- [x] (website) Desktop performance score ≥ 0.8 — 0.88
- [x] (keywords) 'pottery' in a page title or H1
- [x] (keywords) 'pottery' in body copy
- [x] (keywords) Dedicated landing page for 'pottery'
- [ ] (keywords) 'watercolour' in a page title or H1
- [x] (keywords) 'watercolour' in body copy
- [ ] (keywords) Dedicated landing page for 'watercolour'
- [ ] (keywords) 'kids art' in a page title or H1
- [x] (keywords) 'kids art' in body copy
- [ ] (keywords) Dedicated landing page for 'kids art'
- [ ] (keywords) 'date night' in a page title or H1
- [ ] (keywords) 'date night' in body copy
- [ ] (keywords) Dedicated landing page for 'date night'
- [x] (keywords) 'team building' in a page title or H1
- [x] (keywords) 'team building' in body copy
- [x] (keywords) Dedicated landing page for 'team building'
- [ ] (keywords) 'gift cards' in a page title or H1
- [x] (keywords) 'gift cards' in body copy
- [ ] (keywords) Dedicated landing page for 'gift cards'
- [x] (aeo) robots.txt allows AI crawlers — all allowed
- [ ] (aeo) llms.txt present at site root — 404
- [x] (aeo) FAQPage / HowTo JSON-LD — FAQPage
- [x] (aeo) Question-style H2/H3 headings (≥2) — 4 question headings: ['Have a question?', 'Why Choose Happy Hands Pottery and Art Studio?']
- [x] (aeo) sameAs links in JSON-LD
- [ ] (aeo) dateModified / datePublished in JSON-LD
- [x] (gbp) Studio found in Google Places — Happy Hands Pottery Vaughan Metropolitan Centre
- [x] (gbp) Name matches NAP
- [x] (gbp) Phone matches NAP — (437) 747-6991 vs 437-747-6991
- [x] (gbp) Address matches NAP — 201 Millway Ave #11, Concord, ON L4K 5K8, Canada
- [x] (gbp) Website URL matches NAP — https://vau.happyhandspottery.ca/
- [x] (gbp) Primary + secondary categories set — educational_institution · 5 types
- [x] (gbp) Opening hours populated
- [x] (gbp) Reviews present on GBP
- [x] (competitors) 'pottery classes vaughan' in top 5 — studio rank 2
- [x] (competitors) 'pottery classes vaughan' — rating vs top-5 best — ours 5 vs best 5
- [ ] (competitors) 'pottery classes vaughan' — review count vs top-5 best — ours 9 vs best 245
- [ ] (competitors) 'paint night vaughan' in top 5 — not in top 5
- [ ] (competitors) 'paint night vaughan' — rating vs top-5 best — ours — vs best 5
- [ ] (competitors) 'paint night vaughan' — review count vs top-5 best — ours 0 vs best 449
- [x] (reviews) Average rating ≥ 4.5 — 5 (9 reviews)
- [ ] (reviews) Review count ≥ 100 — 9 reviews

### Actions

- **High** — Dedicated landing page for 'watercolour'. Create a dedicated landing page whose URL names 'watercolour'
- **High** — Dedicated landing page for 'kids art'. Create a dedicated landing page whose URL names 'kids art'
- **High** — Dedicated landing page for 'date night'. Create a dedicated landing page whose URL names 'date night'
- **High** — Dedicated landing page for 'gift cards'. Create a dedicated landing page whose URL names 'gift cards'
- **Medium** — Course JSON-LD. Add Course schema to workshop/class pages
- **Medium** — Event JSON-LD. Add Event schema to event pages
- **Medium** — LCP < 2.5 s (mobile lab).
- **Medium** — 'watercolour' in a page title or H1. Work 'watercolour' into a page title or H1
- **Medium** — 'kids art' in a page title or H1. Work 'kids art' into a page title or H1
- **Medium** — 'date night' in a page title or H1. Work 'date night' into a page title or H1
- **Medium** — 'gift cards' in a page title or H1. Work 'gift cards' into a page title or H1
- **Medium** — llms.txt present at site root. Publish /llms.txt describing the studio and key pages
- **Medium** — 'pottery classes vaughan' — review count vs top-5 best.
- **Medium** — 'paint night vaughan' in top 5. Improve ranking for 'paint night vaughan'
- **Medium** — 'paint night vaughan' — rating vs top-5 best.
- **Medium** — 'paint night vaughan' — review count vs top-5 best.
- **Medium** — Review count ≥ 100. Ask happy customers for Google reviews
- **Low** — 'date night' in body copy. Mention 'date night' in the page copy
- **Low** — dateModified / datePublished in JSON-LD. Add dateModified/datePublished to the structured data

### Competitor table — Vaughan VMC

| Query | Rank | Name | Rating | Reviews | Categories |
|---|---|---|---|---|---|
| pottery classes vaughan | 1 | Crock A Doodle Vaughan Maple | 4.7 | 245 | art_studio, point_of_interest, establishment |
| pottery classes vaughan | 2 | Happy Hands Pottery Vaughan Metropolitan Centre | 5 | 9 | educational_institution, art_studio, service, point_of_interest |
| pottery classes vaughan | 3 | Moj Pottery Studio | 4.9 | 187 | store, educational_institution, manufacturer, service |
| pottery classes vaughan | 4 | Bico Studio | 4.9 | 115 | store, point_of_interest, establishment |
| pottery classes vaughan | 5 | Art Spot | 5 | 118 | art_studio, clothing_store, cafe, store |
| paint night vaughan | 1 | Pinot's Palette | 4.8 | 449 | art_studio, event_venue, educational_institution, service |
| paint night vaughan | 2 | Paint Paradise Mobile Studio | 5 | 43 | art_studio, point_of_interest, establishment |
| paint night vaughan | 3 | Crock A Doodle Vaughan Maple | 4.7 | 245 | art_studio, point_of_interest, establishment |
| paint night vaughan | 4 | Tray Arts | 5 | 63 | art_studio, art_gallery, educational_institution, service |
| paint night vaughan | 5 | Studio Blue Art Academy | 4.9 | 46 | educational_institution, art_studio, service, point_of_interest |

**Reviews — Vaughan VMC**: 5 rating · 9 reviews · ~n/a new/month (from returned reviews) · themes: n/a

---

## Files

- Snapshot: `reports/2026-12-28/snapshot.json`
