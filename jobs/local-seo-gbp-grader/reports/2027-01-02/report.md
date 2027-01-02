# Local SEO & GBP Grader — 2027-01-02

Config: `jobs/local-seo-gbp-grader/locations.json` · Places/PSI key: present

## Scorecard

| Location | Score |
|---|---|
| Downtown Brampton | 80.9 / 100 |
| Vaughan VMC | 76.2 / 100 |

## Change since 2026-12-29

- Downtown Brampton: score 83.2 → 80.9 (-2.3)
  - website: 20 → 21.7 (+1.7)
  - keywords: 8 → 8 (+0)
  - aeo: 11 → 11 (+0)
  - gbp: 30 → 30 (+0)
  - competitors: 18 → 12 (-6)
  - reviews: 10 → 10 (+0)
- Vaughan VMC: score 74.3 → 76.2 (+1.9)
  - website: 20 → 21.7 (+1.7)
  - keywords: 6.5 → 6.5 (+0)
  - aeo: 11 → 11 (+0)
  - gbp: 30 → 30 (+0)
  - competitors: 9 → 9 (+0)
  - reviews: 5.7 → 5.7 (+0)

---

## Downtown Brampton

**Online Health Score: 80.9 / 100** (measured on 110 of 115 points)

| Module | Score | Max | Measured |
|---|---|---|---|
| gbp | 30 | 30 | 28/30 |
| website | 21.7 | 25 | 30/25 |
| competitors | 12 | 20 | 15/20 |
| keywords | 8 | 15 | 15/15 |
| aeo | 11 | 15 | 15/15 |
| reviews | 10 | 10 | 7/10 |

Not checked:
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
- [x] (website) LCP < 2.5 s (mobile lab) — LCP 841.5 ms
- [x] (website) CLS < 0.1 (mobile lab) — CLS 0.00175850639591805
- [x] (website) TBT proxy for INP < 200 ms — TBT 186.5 ms
- [x] (website) Desktop performance score ≥ 0.8 — 0.99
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
- [ ] (competitors) 'pottery classes brampton' — review count vs top-5 best — ours 116 vs best 394
- [x] (competitors) 'art classes brampton' in top 5 — studio rank 4
- [x] (competitors) 'art classes brampton' — rating vs top-5 best — ours 4.9 vs best 5
- [ ] (competitors) 'art classes brampton' — review count vs top-5 best — ours 116 vs best 394
- [ ] (competitors) 'paint night brampton' in top 5 — not in top 5
- [ ] (competitors) 'paint night brampton' — rating vs top-5 best — ours — vs best 4.9
- [ ] (competitors) 'paint night brampton' — review count vs top-5 best — ours 0 vs best 464
- [x] (reviews) Average rating ≥ 4.5 — 4.9 (116 reviews)
- [x] (reviews) Review count ≥ 100 — 116 reviews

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
- **Medium** — 'paint night brampton' in top 5. Improve ranking for 'paint night brampton'
- **Medium** — 'paint night brampton' — rating vs top-5 best.
- **Medium** — 'paint night brampton' — review count vs top-5 best.
- **Low** — dateModified / datePublished in JSON-LD. Add dateModified/datePublished to the structured data

### Competitor table — Downtown Brampton

| Query | Rank | Name | Rating | Reviews | Categories |
|---|---|---|---|---|---|
| pottery classes brampton | 1 | Happy Hands Pottery & Art Studio – Downtown Brampton | 4.9 | 116 | educational_institution, art_studio, service, point_of_interest |
| pottery classes brampton | 2 | Crock A Doodle Brampton-West | 4.8 | 394 | art_studio, store, point_of_interest, establishment |
| pottery classes brampton | 3 | Happy Hands Pottery Vaughan Metropolitan Centre | 5 | 10 | educational_institution, art_studio, service, point_of_interest |
| pottery classes brampton | 4 | Glazed Expressions Paint Your Own Pottery & Glass Fusing Studio | 4.9 | 90 | art_studio, service, point_of_interest, educational_institution |
| pottery classes brampton | 5 | The Pottery Hut | 4.8 | 243 | educational_institution, childrens_camp, event_venue, service |
| art classes brampton | 1 | Visual Arts Brampton | 4.6 | 88 | non_profit_organization, association_or_organization, point_of_interest, establishment |
| art classes brampton | 2 | MAGIC FINGERS ART STUDIOS | 4.9 | 54 | educational_institution, service, point_of_interest, establishment |
| art classes brampton | 3 | Crock A Doodle Brampton-West | 4.8 | 394 | art_studio, store, point_of_interest, establishment |
| art classes brampton | 4 | Happy Hands Pottery & Art Studio – Downtown Brampton | 4.9 | 116 | educational_institution, art_studio, service, point_of_interest |
| art classes brampton | 5 | Progressive Art Services | 5 | 6 | store, point_of_interest, establishment |
| paint night brampton | 1 | Pinot's Palette | 4.8 | 464 | art_studio, event_venue, educational_institution, service |
| paint night brampton | 2 | Crock A Doodle Brampton-West | 4.8 | 394 | art_studio, store, point_of_interest, establishment |
| paint night brampton | 3 | The Canvas Creative Studio | 4.9 | 34 | event_venue, point_of_interest, establishment |
| paint night brampton | 4 | Visual Arts Brampton | 4.6 | 88 | non_profit_organization, association_or_organization, point_of_interest, establishment |
| paint night brampton | 5 | MAGIC FINGERS ART STUDIOS | 4.9 | 54 | educational_institution, service, point_of_interest, establishment |

**Reviews — Downtown Brampton**: 4.9 rating · 116 reviews · ~n/a new/month (from returned reviews) · themes: n/a

---

## Vaughan VMC

**Online Health Score: 76.2 / 100** (measured on 105 of 115 points)

| Module | Score | Max | Measured |
|---|---|---|---|
| gbp | 30 | 30 | 28/30 |
| website | 21.7 | 25 | 30/25 |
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
- [x] (website) LCP < 2.5 s (mobile lab) — LCP 827.5 ms
- [x] (website) CLS < 0.1 (mobile lab) — CLS 0.00175850639591805
- [x] (website) TBT proxy for INP < 200 ms — TBT 5 ms
- [x] (website) Desktop performance score ≥ 0.8 — 1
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
- [x] (competitors) 'pottery classes vaughan' in top 5 — studio rank 1
- [x] (competitors) 'pottery classes vaughan' — rating vs top-5 best — ours 5 vs best 5
- [ ] (competitors) 'pottery classes vaughan' — review count vs top-5 best — ours 10 vs best 619
- [ ] (competitors) 'paint night vaughan' in top 5 — not in top 5
- [ ] (competitors) 'paint night vaughan' — rating vs top-5 best — ours — vs best 5
- [ ] (competitors) 'paint night vaughan' — review count vs top-5 best — ours 0 vs best 464
- [x] (reviews) Average rating ≥ 4.5 — 5 (10 reviews)
- [ ] (reviews) Review count ≥ 100 — 10 reviews

### Actions

- **High** — Dedicated landing page for 'watercolour'. Create a dedicated landing page whose URL names 'watercolour'
- **High** — Dedicated landing page for 'kids art'. Create a dedicated landing page whose URL names 'kids art'
- **High** — Dedicated landing page for 'date night'. Create a dedicated landing page whose URL names 'date night'
- **High** — Dedicated landing page for 'gift cards'. Create a dedicated landing page whose URL names 'gift cards'
- **Medium** — Course JSON-LD. Add Course schema to workshop/class pages
- **Medium** — Event JSON-LD. Add Event schema to event pages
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
| pottery classes vaughan | 1 | Happy Hands Pottery Vaughan Metropolitan Centre | 5 | 10 | educational_institution, art_studio, point_of_interest, service |
| pottery classes vaughan | 2 | Crock A Doodle Vaughan Maple | 4.7 | 245 | art_studio, point_of_interest, establishment |
| pottery classes vaughan | 3 | Moj Pottery Studio | 4.9 | 189 | store, manufacturer, educational_institution, point_of_interest |
| pottery classes vaughan | 4 | Bico Studio | 4.9 | 115 | store, point_of_interest, establishment |
| pottery classes vaughan | 5 | Art Masterclass Canada | 4.9 | 619 | art_studio, point_of_interest, establishment |
| paint night vaughan | 1 | Pinot's Palette | 4.8 | 464 | art_studio, event_venue, educational_institution, service |
| paint night vaughan | 2 | Paint Paradise Mobile Studio | 5 | 43 | art_studio, point_of_interest, establishment |
| paint night vaughan | 3 | Crock A Doodle Vaughan Maple | 4.7 | 245 | art_studio, point_of_interest, establishment |
| paint night vaughan | 4 | Studio Blue Art Academy | 4.9 | 46 | educational_institution, art_studio, service, point_of_interest |

**Reviews — Vaughan VMC**: 5 rating · 10 reviews · ~n/a new/month (from returned reviews) · themes: n/a

---

## Files

- Snapshot: `jobs/local-seo-gbp-grader/reports/2027-01-02/snapshot.json`
