# QA — cms.happyhandspottery.ca

Run: 28 December 2026 (UTC) · method: real browser (Chromium) + direct HTTP probes
Scope: CMS host (WordPress/WooCommerce backend), public pages, login, REST, sitemap, headers, TLS.

Host note: cms.happyhandspottery.ca is on **WPX Cloud (LiteSpeed)**, not Vercel — direct requests work, but the WAF returns 403 ("No Index" / "Bot Verification") after rapid non-browser probing, so checks were confirmed in a real browser.

## Summary

| Check | Result |
|---|---|
| Home page | 200 · WooCommerce "coming soon" page ("Where Every Hand Holds a Story") |
| Platform | WordPress **7.2** · WooCommerce **11.3.2** · Yoast SEO · theme/plugin `5s3s v1.1` |
| HTTPS | Let's Encrypt cert valid 19 Dec 2026 → 19 Mar 2027 · HTTP → HTTPS 301 |
| 404 handling | Unknown URL → real WordPress 404 page (240 KB HTML) ✅ |
| Broken images | none (only image is the Jetpack pixel; no alt) ✅ |
| Same-origin resources | 71 requests, 0 failures ✅ |
| Login / admin | `/wp-login.php` login form loads (browser passes bot check); `/wp-admin/` gated ✅ |
| REST API | `/wp-json/` 200 (2 MB index); `/wp-json/wp/v2/users` 403 WAF; `/settings` 401 ✅ |
| xmlrpc | 403 WAF ✅ |
| Sensitive paths | `/.env`, `/.git/config`, `wp-config.php.bak`, `debug.log`, uploads/plugins/themes listing, `license.txt` → 403 ✅ |

## Issues (ranked)

1. **HIGH — WordPress user registration is open.** `/wp-login.php?action=register` serves the full registration form ("Registration confirmation will be emailed to you"). Anyone can create an account on the CMS. Fix: Settings → General → uncheck *Anyone can register* (or gate with a plugin/WAF rule).
2. **HIGH — All XML sitemaps are invalid XML.** `/sitemap_index.xml` and `/post-sitemap.xml` start with a stray newline (`0x0A`) before `<?xml version="1.0" …?>` → browsers/validators fail with *"XML declaration allowed only at the start of the document"* / *"Invalid processing instruction"*. Cause: a file emitting whitespace before `<?php` (theme/plugin) or an output before the Yoast sitemap. Fix: find the leading whitespace (often a blank line after `?>` in `functions.php` or a plugin file), or check with `wp` CLI/health check. The index also lists 17 sub-sitemaps including non-public types (`custom_order_status`, `mailpoet_page`, `et_tb_item_type`, `happy_wall_ad`, `happy_wall_service`, `nuxt_dynamic_content`) — consider excluding them in Yoast.
3. **MEDIUM — The "coming soon" page is indexable.** `<meta name="robots" content="index, follow, max-image-preview:large…">` plus a canonical on the placeholder page. While the store is hidden it should be `noindex`; otherwise Google can index the coming-soon page.
4. **MEDIUM — Missing security headers.** Only `X-Frame-Options: SAMEORIGIN` is present. No `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Permissions-Policy` or `Content-Security-Policy`.
5. **MEDIUM — Slow first byte on the placeholder page.** TTFB ≈ 3.0 s, DOMContentLoaded ≈ 3.45 s, load ≈ 3.58 s for a 48 KB page (x-cache-status: MISS; a warm curl hit was 0.05 s). Check WPX caching rules and the coming-soon template — no reason for a placeholder to take 3 s.
6. **LOW — `/readme.html` is publicly reachable** (WordPress readme). Remove/block it.
7. **LOW — Version disclosure** in generator metas: WordPress 7.2, WooCommerce 11.3.2 (and `5s3s v1.1`) visible in the HTML head.
8. **LOW — Heavy scripts + third-party CDN on a placeholder.** 68 `<script>` tags and 5 external domains (`cdn.jsdelivr.net` — Vue 3 global, splide, tippy, popper, air-datepicker — plus Google Fonts, stats.wp.com, pixel.wp.com) all loaded for the coming-soon page; no SRI on the jsDelivr assets.
9. **LOW — Login form embedded on the public placeholder.** `#customLoginForm.account-popup-form` (email + password, no captcha) renders on the coming-soon page; it is the only form there. Consider removing it until launch.

## Checks that passed

- Title 69 chars, meta description 157 chars, single H1, viewport meta, canonical, Open Graph present, robots.txt present (with Yoast sitemap line and WooCommerce disallows), language `en-US`.
- `robots.txt` reachable at `/robots.txt` (453 B) and points to `https://cms.happyhandspottery.ca/sitemap_index.xml`.
- No mixed content; all assets over HTTPS.
- `/wp-json/wp/v2/settings` → 401 `rest_forbidden` (correct), `/wp-json/wp/v2/users` blocked at the edge (403).

## Next steps (suggested)

- Disable open registration (issue 1).
- Fix sitemap leading newline + trim sub-sitemap list (issue 2), then resubmit in Search Console.
- Set the coming-soon page to `noindex` (issue 3).
- Add HSTS + nosniff + Referrer-Policy (issue 4).
- Remove `readme.html` and hide generator metas if desired (issues 6–7).
