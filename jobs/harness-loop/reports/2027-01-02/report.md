# Harness loop report — 2027-01-02

- Harness: `jobs/harness-loop/harness/router.md` · sha256 `7fe864a71ba6` → `6bc4a26541e6` (changed)
- Exam: `jobs/harness-loop/exam.json` · 39 items · sha256 `473893067e8e` (held out from the editor)
- Execution model (frozen): `deepseek/deepseek-v4.1-flash-1214` · Editor model: `mistralai/ministral-3b-2512` · temperature 0
- Rounds requested: 3 · k: 8 · stop reason: `perfect_score`
- Cost: $0.0102 · 10 calls · 12819 prompt → 14790 completion tokens

## Result

- Baseline v0: **0.846** (33/39)

| Round | Valid candidates | Best candidate score | Score after round | Promoted |
|---|---|---|---|---|
| 1 | 8/8 | 1.000 | 1.000 (39/39) | yes |

- **Final score: 1.000** (39/39)
- Harness file was updated in place with the promoted version; rejected candidates were discarded.

## Promoted edits

- Round 1 candidate 2 (score 1.000): `replace` — - qa-website: general site checks (non-CMS-specific) - qa-cms: wordpress-specific checks (login, sitemap, registration, wp-admin) · rationale: disambiguate CMS vs general site checks

## Final failures (sanitised — same view the editor gets)

- None — exam fully passed.

## Guardrails

- Editor payload keys: `harness` + `failure_log` only; failure rows whitelist `message`, `model_answered`, `failure` — expected labels never leave the scoring path.
- Promotion is strict hill-climbing: a candidate replaces the baseline only on a strictly higher exam score.
- Exam file is read once at start (sha256 recorded); the loop never writes it.
- Re-run: `python3 jobs/harness-loop/loop.py --config jobs/harness-loop/config.json --out jobs/harness-loop/reports`
