# REQUEST — Daily product audit (pricing + product info)

## Goal
Every day, check the product pages of both studios: is the price present and unchanged,
is the product data complete (schema, images, description), and are any dated listings
still live after their date?

## Scope (v1)
- Product pages under `/product/` on bra. and vau. (from a browser-captured HTML cache
  when direct requests are blocked by the 429 checkpoint).
- Price (Product/Offer JSON-LD, fallback to `$` in the page text) and price diff against
  the previous snapshot.
- Product JSON-LD present; image alt coverage ≥ 90%; description ≥ 400 chars.
- Dated titles ("Jan 2nd, 2027") that are in the past.

Out of scope: editing prices, stock/checkout flow, cost/margin analysis (needs COGS data).

## Output
- `jobs/product-audit/reports/<date>/report.md` — table of products with price, schema,
  alt, description length, date, flags; price changes; actions.
- `jobs/product-audit/reports/<date>/snapshot.json` — machine-readable snapshot for diffing.

## Definition of done
- Report + snapshot written and opened; every flag has the product URL.
- Run logged with `scripts/log_run.py`.

## Never
- Change a price or product; treat a 429 as a clean result; invent prices.
