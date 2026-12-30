# Domain email authentication (SPF · DKIM · DMARC · MX)

Job request: [REQUEST.md](REQUEST.md) · Skill: [SKILL.md](SKILL.md)

## Run

```bash
python3 jobs/domain-email-auth/check.py \
  --config jobs/domain-email-auth/config.json \
  --out jobs/domain-email-auth/reports
```

- Read-only: DNS-over-HTTPS (`dns.google`, Cloudflare fallback). No credentials, no mailbox, no sending.
- Optional: `--domain happyhandspottery.ca` (single domain) · `--date 2026-12-30` (report folder apart).
- Output: `reports/<date>/report.md` + `snapshot.json`; diffs against the previous snapshot.

## Scoring (100)

| Module | Max | What earns points |
|---|---|---|
| SPF | 30 | one record (10) · `~all`/`-all` (10) · `_spf.google.com` include (5) · ≤10 lookups (5) |
| DKIM | 30 | selector TXT present, valid key with 2048-bit (30; 1024-bit = 15) |
| DMARC | 25 | valid record (10) · `p=quarantine/reject` 8–10, `none` 4 · `rua=` (5) |
| MX | 15 | matches Google Workspace (10) · record count/priority (5) |

## What the script does NOT check (manual)

- Google Admin shows DKIM **active** (Jass, Workspace Admin)
- Gmail "Show original" SPF/DKIM/DMARC PASS on a live test send
- Mail-Tester 9+/10 · Google Postmaster Tools · full MXToolbox blacklist scan

## Last run

See `reports/<date>/report.md`.
