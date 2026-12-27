# AEO & GBP Grader — 2026-12-27

Config: `locations.json` · Places/PSI key: absent (modules marked Not checked)

## Scorecard

| Location | Score |
|---|---|
| Downtown Brampton | 80 / 100 |
| Vaughan VMC | 80 / 100 |

---

## Downtown Brampton

**Online Health Score: 80.0 / 100** (measured on 40 of 100 points)

| Module | Score | Max | Measured |
|---|---|---|---|
| gbp | — | 30 | not checked |
| website | 21 | 25 | 25/25 |
| competitors | — | 20 | not checked |
| aeo | 11 | 15 | 15/15 |
| reviews | — | 10 | not checked |

Not checked:
- gbp — Not checked — no GOOGLE_MAPS_API_KEY
- competitors — Not checked — no GOOGLE_MAPS_API_KEY
- reviews — Not checked — no GOOGLE_MAPS_API_KEY

### Checks

- [x] (website) HTTPS on every fetched page
- [x] (website) Mobile viewport meta — width=device-width, initial-scale=1
- [x] (website) Homepage title tag (10–70 chars) — 65 chars: 🐴 Pottery & Art Classes in Downtown Brampton | Happy Hands Studio
- [x] (website) Meta description (50–160 chars) — 160 chars
- [x] (website) Exactly one H1 on the homepage — 1 H1: ['Happy Hands Pottery — pottery and art classes in Brampton']
- [x] (website) Images carry alt text (≥90%) — 172/173 images with alt
- [x] (website) No broken links on crawled pages — none (50 unchecked — 429/errors)
- [x] (website) LocalBusiness JSON-LD — Answer, ArtGallery, FAQPage, LocalBusiness, OpeningHoursSpecification, PostalAddress, Question, WebSite
- [ ] (website) Course JSON-LD
- [ ] (website) Event JSON-LD
- [x] (website) Booking CTA present
- [x] (aeo) robots.txt allows AI crawlers — all allowed
- [ ] (aeo) llms.txt present at site root — 404
- [x] (aeo) FAQPage / HowTo JSON-LD — FAQPage
- [x] (aeo) Question-style H2/H3 headings (≥2) — 4 question headings: ['Have a question?', 'Why Choose Happy Hands Pottery and Art Studio?']
- [x] (aeo) sameAs links in JSON-LD
- [ ] (aeo) dateModified / datePublished in JSON-LD

### Actions

- **Medium** — Course JSON-LD. Add Course schema to workshop/class pages
- **Medium** — Event JSON-LD. Add Event schema to event pages
- **Medium** — llms.txt present at site root. Publish /llms.txt describing the studio and key pages
- **Low** — dateModified / datePublished in JSON-LD. Add dateModified/datePublished to the structured data

---

## Vaughan VMC

**Online Health Score: 80.0 / 100** (measured on 40 of 100 points)

| Module | Score | Max | Measured |
|---|---|---|---|
| gbp | — | 30 | not checked |
| website | 21 | 25 | 25/25 |
| competitors | — | 20 | not checked |
| aeo | 11 | 15 | 15/15 |
| reviews | — | 10 | not checked |

Not checked:
- gbp — Not checked — no GOOGLE_MAPS_API_KEY
- competitors — Not checked — no GOOGLE_MAPS_API_KEY
- reviews — Not checked — no GOOGLE_MAPS_API_KEY

### Checks

- [x] (website) HTTPS on every fetched page
- [x] (website) Mobile viewport meta — width=device-width, initial-scale=1
- [x] (website) Homepage title tag (10–70 chars) — 61 chars: 🐴 Pottery & Art Classes in Vaughan (VMC) | Happy Hands Studio
- [x] (website) Meta description (50–160 chars) — 152 chars
- [x] (website) Exactly one H1 on the homepage — 1 H1: ['Happy Hands Pottery — pottery and art classes in Vaughan']
- [x] (website) Images carry alt text (≥90%) — 117/120 images with alt
- [x] (website) No broken links on crawled pages — none (40 unchecked — 429/errors)
- [x] (website) LocalBusiness JSON-LD — Answer, ArtGallery, FAQPage, LocalBusiness, OpeningHoursSpecification, PostalAddress, Question, WebSite
- [ ] (website) Course JSON-LD
- [ ] (website) Event JSON-LD
- [x] (website) Booking CTA present
- [x] (aeo) robots.txt allows AI crawlers — all allowed
- [ ] (aeo) llms.txt present at site root — 404
- [x] (aeo) FAQPage / HowTo JSON-LD — FAQPage
- [x] (aeo) Question-style H2/H3 headings (≥2) — 4 question headings: ['Have a question?', 'Why Choose Happy Hands Pottery and Art Studio?']
- [x] (aeo) sameAs links in JSON-LD
- [ ] (aeo) dateModified / datePublished in JSON-LD

### Actions

- **Medium** — Course JSON-LD. Add Course schema to workshop/class pages
- **Medium** — Event JSON-LD. Add Event schema to event pages
- **Medium** — llms.txt present at site root. Publish /llms.txt describing the studio and key pages
- **Low** — dateModified / datePublished in JSON-LD. Add dateModified/datePublished to the structured data

---

## Files

- Snapshot: `reports/2026-12-27/snapshot.json`
