# REQUEST — Domain email authentication check (SPF, DKIM, DMARC, MX)

## Goal

Check whether happyhandspottery.ca is correctly set up to send and receive email from
Google Workspace, by inspecting public DNS (SPF, DKIM, DMARC, MX) and reporting a
score, per-record status and the exact next action — without touching the DNS panel.

## Scope (v1)

- DNS-over-HTTPS lookups (read-only) for the apex domain `happyhandspottery.ca`.
- **SPF**: exactly one `v=spf1` TXT record; qualifier (`~all` good, `?all` weak, `+all` fail);
  required include `_spf.google.com`; DNS lookup count ≤ 10; ip4/ip6 senders.
- **DKIM**: TXT at `google._domainkey` (and `default._domainkey`); `v=DKIM1; k=rsa; p=…`;
  key size estimate from the public key (want 2048-bit); revoked/empty `p=` = fail.
- **DMARC**: TXT at `_dmarc`; valid `v=DMARC1`; policy `p=none|quarantine|reject`; `rua` reporting address.
- **MX**: records and whether they match Google Workspace (`smtp.google.com`).
- **Blacklist (light)**: Spamhaus DBL via DoH — clean / listed / blocked (not checked).
- Snapshot + diff against the previous run.

Out of scope (manual, listed in every report as NOT CHECKED):
Google Admin "DKIM active" state, Gmail "Show original" on a live test send, Mail-Tester,
Google Postmaster Tools, full MXToolbox blacklist scan, mailbox creation / Mailchimp setup.

## Output

- `jobs/domain-email-auth/reports/<date>/report.md` — findings table, details, Phase 1/2/3
  status, acceptance criteria, diff vs previous run.
- `jobs/domain-email-auth/reports/<date>/snapshot.json` — machine-readable snapshot.

## Acceptance criteria (Phase 3, from the request)

- SPF, DKIM, DMARC all PASS on a live send; exactly ONE SPF record; ZERO blacklist listings;
  Mail-Tester 9+/10.
- Script verifies the DNS half; the live-send half is listed as manual.

## Access & DNS notes

- `admin@happyhandspottery.ca` does NOT have Google Workspace Admin rights — **Jass** completes
  Workspace Admin steps (generate 2048-bit DKIM key selector `google`, then Start authentication).
- WPX DNS panel only allows **adding** records, not editing in place → to change SPF add the
  new record then have WPX support delete the old one. Never leave two SPF records.

## Phase 2 — sending mailbox decision

- **Option A — new Workspace user (news@):** familiar Gmail, isolates admin@; extra paid seat,
  manual unsubscribes, Google sending limits.
- **Option B — Mailchimp / Brevo free tier:** automatic unsubscribes, bounce tracking,
  individual sends; needs tool + DNS setup.
- Both share domain reputation — clean lists, warm-up, low complaints.

## Never

- Do not change DNS, Google Admin, mailboxes, or send test email without the owner's explicit go-ahead.
- Do not mark manual checks (Mail-Tester, Postmaster, Show original) as pass — mark "not checked".
- Do not count a DNSBL "blocked" answer as clean.
