# domain-email-auth
When: on request ("check domain email", "Email DNS"), or monthly / after any DNS or Google Workspace change.
Steps:
 1. Run: python3 jobs/domain-email-auth/check.py --config jobs/domain-email-auth/config.json --out jobs/domain-email-auth/reports
 2. Open reports/<date>/report.md and snapshot.json; read the findings table (SPF / DKIM / DMARC / MX).
 3. Read the "Change since previous run" section — report fixes (e.g. ?all → ~all, DKIM missing → present).
 4. Report only what the script measured. Phase 3 checks (CheckMX, Gmail Show original, Mail-Tester, Postmaster)
    are manual — list them as "NOT CHECKED", never as pass.
 5. Log the run: python3 scripts/log_run.py qa domain-email-auth done jobs/domain-email-auth/reports/<date>/report.md
 6. Commit and push; the job board/graph picks it up.
Never: change DNS records, Google Admin settings, or mailboxes; never send a test email — only report and ask.
Never: mark a DNSBL "blocked" answer as clean; label it "not checked".
Proof: report.md + snapshot.json exist and were read, with the score and the per-record status quoted.
Notes:
 - WPX DNS panel is add-only; replacing the SPF record needs add-new + WPX support delete-old (never two SPF records).
 - Google Admin steps are Jass's (admin@ has no Workspace Admin rights).
