# UAEP — the 8-step work loop (plus 09 Order and 10 Boundary)

Every issue and every MR/PR fills the `<!-- block:uaep -->` block with one line per step.
Any of `UAEP-01` … `UAEP-08` missing, empty or left as a `<placeholder>` fails validation (exit 24).

## The steps

| Key | Step | What to write |
|---|---|---|
| `UAEP-01-Understand` | Understand | objective, constraints, acceptance |
| `UAEP-02-Assess` | Assess | complexity, risk, dependencies |
| `UAEP-03-Plan` | Plan | steps; tier: `full (planning review ID)`, `short` or `none` |
| `UAEP-04-Execute` | Execute | scope, branch, MR or PR, rollback |
| `UAEP-05-Validate` | Validate | test IDs and commands actually run |
| `UAEP-06-Recover` | Recover | root cause first; escalate to the owner after 2 attempts |
| `UAEP-07-Learn` | Learn | `memory domain=<domain> key=<key>` (or where the lesson was queued) |
| `UAEP-08-Handoff` | Handoff | resume packet location (commit, MR/PR, CI run, test output) |

## 09 Order

Run 01 to 08 in sequence — do not skip back to Execute without finishing Validate and Recover.

## 10 Boundary

Finishing the 8 steps does **not** prove quality. Add the line `UAEP-10: UAEP done != CTO PASS`.
CTO7 (see `docs/rules/cto7.md`) decides quality: `L3`, `L5` and `L6` may never be N/A, and
`L7 Judgment` cannot override a FAIL in L1–L6.

## Planning tiers (recorded in `UAEP-03-Plan`)

- **full** — milestone starts, architecture changes, risky or irreversible changes. Needs a full
  planning review comparing options and risks; record its ID (e.g. a CEDP run ID) in `UAEP-03-Plan`.
- **short** — normal scoped tasks: the short UAEP checklist and CTO7 proof block.
- **none** — pure docs, comments or typo edits: no planning review, but the validator still
  expects all three blocks, filled briefly.

## Recover (2 attempts, then escalate)

Record: failing command and output · root cause · different approach tried · re-validation result ·
attempt count `__ / 2` · rollback. After 2 failed attempts, stop and escalate to the owner.

## Validator

```bash
python3 scripts/trace_check.py --roadmap docs/roadmap.md --file description.md
```

| Exit | Meaning |
|---|---|
| 0 | valid |
| 2 | setup error (bad arguments, roadmap missing/unreadable, API failure) |
| 21 | traceability missing (Roadmap-Stage/Spec missing, empty or placeholder; placeholder Spec-Hash) |
| 22 | stage or spec wrong (unknown stage; Spec without anchor; missing spec file or heading) |
| 23 | spec drift (recorded Spec-Hash differs from the current section) |
| 24 | UAEP incomplete (block missing or any UAEP-01…08 missing/placeholder) |
| 25 | CTO7 invalid (block/layer missing, bad format, placeholder proof/reason, L3/L5/L6 marked N/A) |
| 26 | milestone gate failed (PENDING/FAIL layer, missing/incomplete summary, unknown stage, L7 PASS with an L1–L6 FAIL) |
