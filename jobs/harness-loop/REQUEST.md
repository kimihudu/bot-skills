# REQUEST — Automated Loop-Written Harness ("The End of Harness Engineering")

## Goal

Stop hand-writing the instruction file Hermes follows for a task and treat it as a **disposable
artifact that a loop rewrites**. Keep a human-authored held-out exam as the only source of truth;
let a small editor model mutate the harness each round from failure traces; promote the candidate
that scores highest on the exam, using a frozen execution model. Ship the improved harness back
into the repo so Hermes actually uses it.

## PRD (as received)

**Core concept:** automated iterative optimization of LLM agent harnesses (prompts, wrappers,
routing/scaffolding files) without modifying the foundation model's weights.

**Problem:** hand-written harnesses are static, single-guess configurations written once by a human
and shipped unscored; over time they go stale, unmonitored and suboptimal.

**Proposed solution:** shift human engineering effort from writing runtime harness code to defining
an objective held-out scoring set (exam). An automated optimization loop then uses a lightweight
editor model to iteratively mutate, evaluate and promote harness versions against a frozen
execution model.

### Roles

| Component | Artifact owned | Cadence | Responsibilities |
|---|---|---|---|
| Human engineer | held-out scoring set Q and baseline harness h0 | once, pre-loop | defines ground-truth questions/tests; initializes h0; no manual harness edits once the loop starts |
| Editor model (small LLM) | candidate edits e1..e8 | every round | analyses failure traces from the previous round; generates 8 targeted candidate modifications to the current harness; never sees Q |
| Execution model (big LLM) | task outputs | every round | frozen (no fine-tuning); runs the task and scores candidates |
| Harness file hn | disposable runtime wrapper | rewritten every round | evolves v0 → v1 → … → vn; rejected candidates discarded |

### Loop (Algorithm 1)

1. **Initialisation** — load baseline harness h0, frozen execution model M, held-out set Q.
2. **Failure analysis** — run hn on M, collect failure cases F.
3. **Candidate generation** — prompt the small editor model with F and hn to produce k = 8 distinct
   candidate edits E. Constraint: the editor must never see Q (prevents overfitting / leakage).
4. **Evaluation** — for each e in E: apply to hn, score on Q with M → s(e).
5. **Selection & promotion** — promote the single highest-scoring candidate; discard the other 7.
6. **Iteration** — n ← n + 1 until target rounds (e.g. 6) or convergence.

### Success metrics & guardrails

- **Primary metric:** monotonic improvement of held-out score across rounds (v1 > v0 … vN) vs the
  hand-written baseline v0.
- **Data isolation:** strict separation between failure logs F (given to the editor) and the
  held-out set Q (used only for scoring/promotion).
- **Core principle:** "write the exam before the code" — harness files are disposable; the exam is
  the primary engineering asset.

## Adaptation for this repo (v1)

- **Harness optimised:** the Hermes callout-routing harness at `jobs/harness-loop/harness/router.md`
  (how Hermes maps a user message to one job id from `jobs.json`). It is a real instruction file the
  agent reads, it has deterministic grading, and improving it directly improves "update yourself".
- **Held-out set Q:** `jobs/harness-loop/exam.json` — 24 human-labelled messages → exact job id.
  Frozen: the loop refuses to run if it is edited by the loop (sha256 recorded per run) and only
  reads it in the scoring path (never in the editor prompt path).
- **Execution model M (frozen):** `deepseek/deepseek-v4.1-flash-1214` (Hermes default), `temperature=0`,
  one call per candidate covering all exam items; scored in code, not by a judge model.
- **Editor model:** `mistralai/ministral-3b-2512` — a 3B model, closest to the PRD's "small 4B editor".
- **Failure logs F:** sanitized to `{message, model_answered, failure}` only — no expected labels,
  no exam ids, no scores per item. `sanitize_failures()` whitelists the keys; `--self-check` asserts
  that extra keys such as `expected` never reach the editor payload.
- **Rounds / k:** default 3 rounds × 8 candidates (config `rounds`, `k`); CLI `--rounds N --k N`.
- **Promotion rule:** strict hill-climb — a candidate is promoted only if it beats the current
  baseline (ties and regressions discarded); stop early at score 1.0 or after `convergence_patience`
  rounds without improvement.
- **Promoted harness written back** to `jobs/harness-loop/harness/router.md` (override: `--no-apply`);
  every round's winner is saved under `reports/<date>/`.
- **Budget guard:** `max_cost_usd` in config; the loop stops and reports if the API-reported cost
  exceeds it.

## Acceptance criteria

1. `python3 jobs/harness-loop/loop.py --self-check` passes (JSON extraction, edit application,
   grading, failure-sanitisation guard).
2. A real run writes `reports/<date>/report.md` + `snapshot.json` showing baseline score v0, each
   round's candidate scores, promotions and final score vN.
3. The editor payload contains no held-out label fields (checked by self-check + recorded in the
   snapshot).
4. The promoted harness (vN) is left in `harness/router.md` with at least the same score as v0;
   rejected candidates are discarded.
5. The run is logged in `runs.jsonl` and the job is registered in `jobs.json`, `JOBS.md`, `README.md`,
   `routines.csv`.
