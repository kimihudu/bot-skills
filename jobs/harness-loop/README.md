# Harness loop — automated loop-written harness

Job request: [REQUEST.md](REQUEST.md) · Skill: [SKILL.md](SKILL.md)

Hill-climbing loop that rewrites an instruction file ("harness") instead of hand-writing it.
The harness optimised here is the Hermes **callout router** at `harness/router.md`: how Hermes maps
a user message to one job id from `jobs.json`. The exam (`exam.json`, 39 human-labelled messages → job
id) is the asset; the harness is disposable.

## Loop

```
h0 ──(frozen exec model on exam Q)──▶ failures F (sanitised)
   ──(small 3B editor, never sees Q)──▶ k = 8 candidate edits
   ──(frozen exec model on Q, each)──▶ scores
   ──(strict hill-climb)─────────────▶ promote the best if it beats the current baseline
   … repeat up to N rounds / perfect score / no-improvement patience / budget cap
```

| Role | Model / file |
|---|---|
| Execution model (frozen, never tuned) | `deepseek/deepseek-v4.1-flash-1214`, temperature 0 |
| Editor model (small) | `mistralai/ministral-3b-2512` (3B) |
| Held-out exam Q | `exam.json` (frozen; the loop never writes it) |
| Harness hn | `harness/router.md` — rewritten in place when a candidate is promoted |

## Run

```bash
python3 jobs/harness-loop/loop.py --self-check          # offline: parsing, edits, grading, isolation guard
python3 jobs/harness-loop/loop.py \
  --config jobs/harness-loop/config.json \
  --out jobs/harness-loop/reports                        # writes reports/<date>/
```

Options: `--rounds N` · `--k N` · `--date YYYY-MM-DD` · `--no-apply` (do not rewrite the harness) ·
`--execution-model` / `--editor-model` overrides.

Auth: `~/.hermes/auth.json` (`providers.nous.agent_key`, short-lived) or `NOUS_API_KEY` in the env.
Nothing is printed from the key.

## Config (`config.json`)

| Key | Default | Meaning |
|---|---|---|
| `harness` / `exam` | paths | what is optimised / what scores it |
| `execution_model` | `deepseek/deepseek-v4.1-flash-1214` | frozen scorer |
| `editor_model` | `mistralai/ministral-3b-2512` | 3B editor proposing edits |
| `rounds` / `k` | 3 / 8 | loop rounds and candidates per round |
| `max_harness_chars` | 6000 | edits that grow the harness past this are rejected |
| `max_cost_usd` | 1.0 | loop stops and reports when API-reported cost exceeds this |
| `convergence_patience` | 2 | stop after this many rounds with no promotion |
| `min_exam_items` | 8 | refuse to run on a tiny exam |

## Outputs (`reports/<date>/`)

- `report.md` — baseline v0, round table (valid candidates, best score, score after, promoted), promoted
  edits, sanitised final failures, guardrails, stop reason, cost.
- `snapshot.json` — full machine-readable record: every candidate (op, text, rationale, score, error),
  usage/cost, exam sha256, harness sha256 before/after, timings.
- `harness-final.md` — copy of the promoted harness.

## Guardrails

- **Data isolation:** the editor payload contains only `harness` + `failure_log`; failure rows are
  whitelisted to `{message, model_answered, failure}` — expected labels, item ids and scores per item
  never leave the scoring path. `--self-check` asserts this.
- **No partial credit:** a truncated/malformed reply scores 0 (`truncated_reply` / `unparseable_reply`),
  never a partial extraction.
- **Strict hill-climb:** ties and regressions are discarded; the harness only changes on a strictly
  higher exam score. Rejected candidates are dropped (they stay only in `snapshot.json`).
- **Exam is read-only:** read once at start, sha256 recorded in the report; the loop never writes it.
- Held-out means held out from the editor, not secret: this repo is public, so the exam file is
  committed (see open issue about repo visibility).
- Edits are plain-text `append` / `prepend` / `replace` ops; markdown headings, emoji and format
  changes are discouraged by the editor prompt because they break the JSON answer contract.

## Run result (2027-01-02)

- Baseline v0: **0.846** (33/39) — 6 failures, all CMS/sitemap messages routed to `qa-website`
- Round 1: 8/8 valid edits; best candidate (a `replace` of the `qa-website` line that adds a clear
  `qa-cms` line: login, sitemap, registration, wp-admin) scored **1.000** → promoted
- Stop reason `perfect_score`; cost **$0.0102** (10 calls); harness `router.md` rewritten in place

Full detail: `reports/2027-01-02/report.md`, `reports/2027-01-02/snapshot.json`.
