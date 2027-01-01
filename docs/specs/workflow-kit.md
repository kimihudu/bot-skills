# Agent workflow kit

The rules, templates and checks that make any agent work the same way in this repo.
Source PRD: `gitlab-agent-workflow-kit/` (skill + `references/prd.md`).

## Rules

`AGENTS.md` is the entry point. It links `docs/rules/cod.md` (clarify first, challenge flawed plans,
do exactly what was asked), `docs/rules/uaep.md` (8-step loop, order and boundary) and
`docs/rules/cto7.md` (seven quality layers; L3/L5/L6 never N/A; L7 cannot override a FAIL).

## Traceability

Every issue and MR/PR carries `<!-- block:traceability -->` with `Roadmap-Stage` from
`docs/roadmap.md`, `Spec` as `<path>#<heading-slug>` and `Spec-Hash: sha256:<hex>` — the SHA-256 of
the spec section from its heading to the next heading of the same or higher level, LF line endings,
trailing blank lines removed, one final LF. `uaep`, `cto7` and (milestone close) `uaep-summary`
blocks follow the same `Key: Value` format.

## Templates

`.github/ISSUE_TEMPLATE/task.md` (with YAML front matter), `.github/pull_request_template.md`,
`.github/PULL_REQUEST_TEMPLATE/milestone-close.md`, plus `docs/templates/adr.md` for decision records.

## Checks

`scripts/check.sh lint|contract|all` — one script for local and CI. Missing required file or tool
fails; a skip is never a pass. `contract` runs `tests/contract.sh` and `tests/trace_check_test.sh`.
`scripts/trace_check.py --roadmap docs/roadmap.md --file <description.md>` validates the blocks and
exits `0` valid, `2` setup error, `21` traceability missing, `22` stage/spec wrong, `23` spec drift,
`24` UAEP incomplete, `25` CTO7 invalid, `26` milestone gate failed.

## CI

`.github/workflows/agent-checks.yml` runs `lint`, `contract` and `traceability` on pull requests
(including `edited`, so fixing the description reruns the check) and `lint` + `contract` on pushes to
`main`. The traceability job reads the PR body and every issue named by `Closes`, `Fixes` or
`Resolves` with the built-in `GITHUB_TOKEN`. An optional drift workflow (`agent-drift.yml`, schedule)
runs `scripts/trace_drift.py` once that script exists.

The workflow file is kept at `docs/templates/agent-checks.yml` until it is installed at
`.github/workflows/agent-checks.yml` — a token without the Workflows scope cannot push workflow
files, so the owner copies or approves it.

## Branch protection

`main` is protected: pull request required, status checks `lint`, `contract` and `traceability`
required, approvals required and stale approvals dismissed, Code Owners review required
(`.github/CODEOWNERS`), and admins may not bypass. The owner merges; agents never push to `main`.
