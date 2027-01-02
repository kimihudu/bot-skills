# harness-loop
When: on request ("Harness loop", "improve your router harness", "update yourself"), monthly, or after
adding/renaming a job in `jobs.json` (the exam labels must still match `jobs.json` ids).
Steps:
 1. Self-check: python3 jobs/harness-loop/loop.py --self-check (expects "self-check: OK (22 checks passed)").
 2. Run the loop: python3 jobs/harness-loop/loop.py --config jobs/harness-loop/config.json --out jobs/harness-loop/reports
 3. Read reports/<date>/report.md and snapshot.json; quote baseline v0, per-round table, final score,
    stop_reason, promoted edit and cost.
 4. If promoted, harness/router.md was rewritten in place — show the promoted edit from the report.
 5. Log: python3 scripts/log_run.py default harness-loop done jobs/harness-loop/reports/<date>/report.md
 6. Commit on a branch and open a PR (main is protected) — never push straight to main.
Never: let the editor see exam.json or expected labels (loop.py enforces this — do not add them to the
failure log); hand-edit the harness while a run is in progress; treat a tie with the baseline as a
promotion; report a score the script did not measure. If the API returns 401, the Nous agent_key in
~/.hermes/auth.json expired — refresh it (hermes -z ok) or export NOUS_API_KEY.
Proof: report.md + snapshot.json exist and were read, with the quoted scores and cost.
