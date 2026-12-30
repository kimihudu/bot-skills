# Domain email authentication — happyhandspottery.ca

Run: 2026-12-30 (UTC) · method: DNS-over-HTTPS (`dns.google`, Cloudflare fallback) · read-only, no mailbox access

## Score: 89/100

SPF 30/30 · DKIM 30/30 · DMARC 14/25 · MX 15/15

## Current findings

| Record | Current value | Status | Action needed |
|---|---|---|---|
| SPF | v=spf1 a mx a:happyhandspottery.ca ip4:67.202.92.18 ip4:198.60.193.18 ip4:198.60.193.145 ip4:208.100.34.151 include:_spf.google.com ~all | PASS — one record, ends in ~all | Keep exactly one SPF record |
| DKIM | google._domainkey.happyhandspottery.ca present (2048-bit rsa) | PASS — DKIM present (google, 2048-bit RSA) | DNS record is in place. Manual: confirm Google Admin shows DKIM active, then Send test |
| DMARC (`_dmarc`) | v=DMARC1; p=none; | WARN — v=DMARC1; p=none (no rua) | p=none — monitoring only; move to p=quarantine after 2–4 weeks of clean reports; No rua= reporting address — add rua=mailto:dmarc@… to receive aggregate reports |
| MX | 1 smtp.google.com | PASS — MX 1 smtp.google.com | None |

**Access / DNS notes**
- DNS is managed at WPX — the WPX DNS panel only allows adding records, not editing in place; to replace the SPF record, add the new one and ask WPX support to delete the old one (never leave two SPF records).
- admin@happyhandspottery.ca has no Google Workspace Admin rights — Jass completes the Workspace Admin steps (DKIM generation + Start authentication).
- Google Workspace mailbox: MX = 1 smtp.google.com.

## Details

### SPF

- `v=spf1 a mx a:happyhandspottery.ca ip4:67.202.92.18 ip4:198.60.193.18 ip4:198.60.193.145 ip4:208.100.34.151 include:_spf.google.com ~all`
- SPF records found: **1** (must be exactly 1) · TXT records on apex: 3
- DNS lookups: 4 of 10 · mechanisms: a, mx, a:happyhandspottery.ca, ip4:67.202.92.18, ip4:198.60.193.18, ip4:198.60.193.145, ip4:208.100.34.151, include:_spf.google.com
- Qualifier: **~all** · includes: _spf.google.com
- ip4 senders: 67.202.92.18, 198.60.193.18, 198.60.193.145, 208.100.34.151 · ip6: —

### DKIM

- Selectors checked: google, default
- google._domainkey.happyhandspottery.ca: 2048-bit rsa · valid: True
- Google Admin activation state: **not checked** (requires Workspace Admin login — Jass)

### DMARC

- `v=DMARC1; p=none;`
- Policy: **p=none** · sp=— · pct=100 (default) · rua=none

### MX

- 1 smtp.google.com
- Expected: smtp.google.com, aspmx.l.google.com

### Domain blacklist (light check)

- Spamhaus DBL: **clean** — NXDOMAIN — domain not listed in Spamhaus DBL
- Full multi-blocklist scan: **not checked** by script — run MXToolbox blacklist check (manual)

## Phase 1 — domain authentication tasks

| Task | Owner | Script-verified status | Acceptance criteria |
|---|---|---|---|
| 1.1 Add DKIM | Jass (Workspace Admin) + WPX | DNS record present | TXT google._domainkey resolves publicly and Google Admin shows DKIM active (Google Admin part = manual) |
| 1.2 Fix SPF | Jass / IT (WPX) | PASS — one record, ends in ~all | Exactly ONE SPF TXT record ending in ~all |
| 1.3 Review DMARC | Jass / Mochi | WARN — v=DMARC1; p=none (no rua) | v=DMARC1; p=none; valid at launch; follow-up logged for rua + p=quarantine |

## Phase 2 — sending mailbox vs mailing tool (decision, not a DNS check)

- **Option A — new Workspace user (e.g. news@):** familiar Gmail, isolates admin@; costs an extra seat; manual unsubscribes; Google sending limits apply.
- **Option B — Mailchimp / Brevo free tier:** automatic unsubscribes, bounce tracking, individual sends; needs initial tool + DNS setup.
- Both share the domain reputation of happyhandspottery.ca — clean lists, gradual warm-up, low complaints.

## Phase 3 — verification checks (manual — NOT checked by this script)

- ☐ Google Admin Toolbox CheckMX — https://toolbox.googleapps.com/apps/checkmx/
- ☐ MXToolbox SuperTool (spf:, dkim::google, dmarc:, blacklist) — https://mxtoolbox.com/SuperTool.aspx
- ☐ Gmail 'Show original' — SPF/DKIM/DMARC PASS on a live test send — https://mail.google.com/
- ☐ Mail-Tester score 9+/10 — https://www.mail-tester.com/
- ☐ Google Postmaster Tools (reputation + spam rate) — https://postmaster.google.com/

Script can only confirm the DNS records. Deliverability PASS results (Gmail Show original, Mail-Tester, Postmaster Tools) must be captured from a real test send before launch.

## Acceptance criteria

| Criterion | Status |
|---|---|
| SPF PASS | yes |
| DKIM PASS (DNS record) | yes |
| DMARC valid record | yes — p=none (monitor mode) |
| Exactly one SPF record | yes |
| MX healthy | yes |
| Zero blacklist listings | Spamhaus DBL clean only — full check manual |
| Mail-Tester 9+/10 | not checked — manual |

## Change since previous run

- First run — no previous snapshot to compare against.

## Notes & limits

- Read-only: DNS-over-HTTPS only. No mailbox, no Google Admin, no sending.
- DNS answers can be cached by the resolvers (TTL shown in snapshot.json); wait for TTL before re-checking a change.
- WPX DNS panel allows adding records only — to change SPF, add the new record then have WPX support delete the old one (never leave two SPF records).
- admin@happyhandspottery.ca has no Google Workspace Admin rights — Jass completes the Workspace Admin steps.

