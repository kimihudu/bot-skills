---
name: gitlab-agent-workflow-kit
description: "Use when adding agent workflow rules, templates and CI."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [gitlab, github, agents, workflow, uaep, cto7, traceability, ci, prd]
---

# GitLab / GitHub agent workflow kit

Source PRD: **PRD: Agent Workflow Cookbook for GitLab and GitHub** —
https://prd-gitlab-agent-workflow-kit-2lxn.pages.grok.bot/ (full text: `references/prd.md`).

One small set of files + settings that makes **any** agent (any vendor/CLI) work the same reliable way
on a GitLab or GitHub repo: every issue / MR / PR links to roadmap + spec and carries its evidence;
CI blocks the change when evidence is missing. Rules, validator and tests are shared; only template
paths, CI file, protection settings and tokens differ by platform.

## When to use

- Setting up an agent workflow on a GitLab or GitHub repo (rules, templates, CI gates, branch protection).
- Auditing an existing repo against the kit ("is merge blocked by a failing check?", "is traceability enforced?").
- Writing / validating AGENTS.md, docs/rules, roadmap, specs, ADR, issue/MR/PR templates.

## Roles

- **Owner** — approves every merge/publish; reads proof; final decision.
- **Lead agent** — splits work into issues tied to a roadmap stage + spec section; one file owner per worker.
- **Worker agents** — read `AGENTS.md`, fill templates, run checks locally, open MR/PR.
- **Reviewer agent** — runs the checks first, then reviews against acceptance criteria + evidence.

## Files to install

| Component | Both platforms | GitLab path | GitHub path |
|---|---|---|---|
| Rules | `AGENTS.md`, `docs/rules/` | same | same |
| Issue template | same content | `.gitlab/issue_templates/Default.md` | `.github/ISSUE_TEMPLATE/task.md` + YAML front matter |
| MR/PR template | same content | `.gitlab/merge_request_templates/Default.md` | `.github/pull_request_template.md` |
| Milestone-close | same content | `.gitlab/merge_request_templates/Milestone-Close.md` | `.github/PULL_REQUEST_TEMPLATE/milestone-close.md` |
| Roadmap / specs | `docs/roadmap.md`, `docs/specs/` | same | same |
| CI + validator | `scripts/check.sh`, `scripts/trace_check.py`, `tests/` | `.gitlab-ci.yml` | `.github/workflows/agent-checks.yml` |
| Decisions / handoffs | `docs/adr/`, `docs/handoffs/`, `docs/templates/adr.md` | same | same |
| Code owners | one file | `CODEOWNERS` (root, `docs/` or `.gitlab/`) | `.github/CODEOWNERS` |

GitHub only reads templates that are on the **default branch**. Milestone-close PR: open with
`?template=milestone-close.md` or copy the template when creating the PR.

### Rule layer (shared)

- `docs/rules/cod.md` — clarify first, challenge flawed plans, then do exactly what was asked; save confirmed owner preferences.
- `docs/rules/uaep.md` — 8-step loop `01 Understand, 02 Assess, 03 Plan, 04 Execute, 05 Validate, 06 Recover, 07 Learn, 08 Handoff`, plus `09 Order` (run 01→08 in sequence) and `10 Boundary`.
- `docs/rules/cto7.md` — 7 quality layers: `L1 Shape, L2 Static, L3 Testing, L4 Formal, L5 Runtime, L6 Feedback, L7 Judgment`.
- **Boundary:** finishing UAEP ≠ CTO PASS. `L3`, `L5`, `L6` may **never** be N/A. L7 Judgment cannot override a FAIL in L1–L6.
- **Tiers:** `full` (milestone start, architecture, risky/irreversible — planning review ID recorded in `UAEP-03-Plan`) · `short` (normal scoped task) · `none` (docs/comments/typos only) — validator still expects all three blocks, filled briefly.
- `AGENTS.md` is the entry point for every agent; other instruction files point to it.

## Traceability blocks (machine-checked)

Wrap fields in `<!-- block:<name> -->` … `<!-- /block:<name> -->`, one `Key: Value` per line.
Block names: `traceability`, `uaep`, `cto7`, `uaep-summary` (milestone close only).

### traceability

```
<!-- block:traceability -->
Roadmap-Stage: S1
Spec: docs/specs/app.md#login
Spec-Hash: sha256:<64 hex>
<!-- /block:traceability -->
```

- **Spec** = `<repo path>#<heading slug>`; use simple lowercase headings so GitLab and GitHub slugs match.
- **Spec-Hash** = `sha256:` + SHA-256 of the spec section: from its heading to the next heading of the same or higher level; line endings normalized to LF; trailing blank lines removed; one final LF. Always record it — omitting it disables drift detection.
  - Reference check: `"# Login\n\nUsers sign in with email.\n"` → `58865a5b7cfda42fc8ef0d2eba3b9a306ff930b566cfb1fb5a38af38bb839f5c`.
- **Roadmap** `docs/roadmap.md` holds the single list of valid `Roadmap-Stage` values inside `<!-- roadmap-stages:start -->` … `<!-- roadmap-stages:end -->` as TOML:

```toml
[traceability]
stale_days = 14
default_spec_doc = "docs/specs/app.md"

[[stages]]
id = "S1"
milestone = "First release"
status = "specced"
spec_doc = "docs/specs/app.md"
```

### uaep (issue + every MR/PR + milestone close)

```
<!-- block:uaep -->
UAEP-01-Understand: <objective, constraints, acceptance>
UAEP-02-Assess: <complexity, risk, dependencies>
UAEP-03-Plan: <steps; tier: full (planning review ID) | short | none>
UAEP-04-Execute: <scope, branch, MR or PR, rollback>
UAEP-05-Validate: <test IDs and commands>
UAEP-06-Recover: <root cause first; escalate after 2 attempts>
UAEP-07-Learn: memory domain=<domain> key=<key>
UAEP-08-Handoff: <resume packet location>
UAEP-10: UAEP done != CTO PASS
<!-- /block:uaep -->
```

### cto7 (issue + every MR/PR + milestone close)

```
<!-- block:cto7 -->
L1-Shape: required | proof: <modular path, no dead code> | result: PENDING
L2-Static: required | proof: <lint command> | result: PENDING
L3-Testing: required | proof: <test IDs and command> | result: PENDING
L4-Formal: N/A: <reason>
L5-Runtime: required | proof: <runtime command or log> | result: PENDING
L6-Feedback: required | proof: <CI run or board signal> | result: PENDING
L7-Judgment: required | proof: owner review | result: PENDING
<!-- /block:cto7 -->
```

### uaep-summary (milestone-close MR/PR only)

```
<!-- block:uaep-summary -->
CEDP-Run-ID: <planning review ID from milestone start>
UAEP-Summary: <completion summary of steps 01 to 08 across the milestone>
Learn-Stored: <memory key or queued path>
Handoff-Doc: docs/handoffs/<stage>-<YYYY-MM-DD>.md
<!-- /block:uaep-summary -->
```

Keep the key name `CEDP-Run-ID` verbatim when reusing the validator.

### Templates

- **Issue** — three blocks (traceability, uaep, cto7) + sections `1. Goal, 2. File tree, 3. Proposed code, 4. Contract, 5. Acceptance, 6. Test IDs, 7. Dependencies and time estimate, 8. Checklists` with Definition of Ready / Recover (6 items, attempt count `__ / 2`) / Handoff / Definition of Done (`sh scripts/check.sh all` passed with 0 skips; every required CTO7 layer has evidence; lesson stored or queued).
- **MR/PR** — same three blocks + `Closes #<issue>` + `## Summary` + `## Verification` (check all passed 0 skips · traceability passed · evidence filled before merge).
- **Milestone-close** — `Milestone-Close: <stage>` + three blocks + `uaep-summary` + seven-row scorecard (Layer | Status | Evidence). Closes only when every required layer is PASS or WARN with evidence; PENDING/FAIL blocks; planning review must have run before the milestone started; owner merges, then closes the milestone.
- **GitHub issue template front matter:** `name: Agent task`, `about: Define a task with its spec and evidence requirements`, `title: ""`, `labels: []`.
- **ADR** `docs/adr/ADR-NNNN-<title>.md` from `docs/templates/adr.md`: title, Date, Status (proposed / accepted / replaced by ADR-NNNN), Context, Decision, Options considered, Consequences and how to undo it.

## CI checks and exit codes

One script `scripts/check.sh` used locally and in CI. Missing required file or tool = FAIL; a skip is never a pass.

- `sh scripts/check.sh lint` — required files + project linter (e.g. ShellCheck)
- `sh scripts/check.sh contract` — required files + `tests/contract.sh` + `tests/trace_check_test.sh`
- `sh scripts/check.sh all` — both
- Validator: `python3 scripts/trace_check.py --roadmap docs/roadmap.md --file <description.md>` (same form on both platforms).

| Exit | Meaning | Trigger |
|---|---|---|
| 0 | Valid | all required blocks valid |
| 2 | Setup error | bad args; roadmap missing/unreadable; API failure |
| 21 | Traceability missing | Roadmap-Stage or Spec missing/empty/placeholder; placeholder Spec-Hash |
| 22 | Stage or spec wrong | unknown Roadmap-Stage; Spec without anchor; missing spec file or heading |
| 23 | Spec drift | recorded Spec-Hash differs from current section (drift check uses same code) |
| 24 | UAEP incomplete | missing UAEP block or any UAEP-01…08 missing/placeholder |
| 25 | CTO7 invalid | missing block/layer, bad format, placeholder proof/reason, L3/L5/L6 marked N/A |
| 26 | Milestone gate failed | milestone close with PENDING/FAIL layer, missing/incomplete summary, unknown stage; or L7 PASS while L1–L6 has a FAIL |

**GitLab** `.gitlab-ci.yml`: stages `[check]`; workflow rules: `schedule`, `merge_request_event`, branch skip when `$CI_OPEN_MERGE_REQUESTS`, then branch. Jobs: `lint` (`koalaman/shellcheck-alpine:stable`, `sh scripts/check.sh lint`), `contract` (`python:3.12-alpine`, `apk add --no-cache bash`, `sh scripts/check.sh contract`), `traceability` (MR events only; `python:3.12-alpine`, `apk add --no-cache bash curl jq`; fetch MR via `$CI_API_V4_URL/projects/$CI_PROJECT_ID/merge_requests/$CI_MERGE_REQUEST_IID`, auth header `PRIVATE-TOKEN: $GITLAB_TRACE_TOKEN` if set else `JOB-TOKEN: $CI_JOB_TOKEN`; check MR description then every issue matched by `(closes|fixes|resolves) #[0-9]+`). Optional `drift` job on schedule running `python3 scripts/trace_drift.py` — **remove it until that script exists** (otherwise job fails). Full snippets: `references/prd.md` §5.2. GitLab may not rerun the pipeline when only the description changes → start a new pipeline after editing evidence.

**GitHub** `.github/workflows/agent-checks.yml`: `on: pull_request: types: [opened, edited, synchronize, reopened, ready_for_review]` + `push: branches: [main]`; `permissions: contents: read`; jobs `lint`, `contract` (setup-python 3.12), `traceability` (`if: github.event_name == 'pull_request'`, permissions contents+issues+pull-requests read, env `GH_TOKEN: ${{ github.token }}`, fetch PR body via API, run validator, then each linked issue). Pass only the PR number through env, fetch text in the job — stay on `pull_request`, **never** `pull_request_target`. Optional drift workflow with `on: { schedule: [{ cron: "17 6 * * *" }] }` (runs only on default branch). If lint uses ShellCheck, install it on the runner. Full snippet: `references/prd.md` §5.3.

## Tokens (owner sets up, never commit)

- **GitLab:** fine-grained PAT preferred — Code Download + Code Push, Merge requests read/write, Issues read/write, Pipelines read. Git over HTTPS may still refuse it (API works) → use API batch commits or a classic PAT (`api`, `write_repository`). Deploy token = git only, one project. Project/group access tokens need Premium/Ultimate.
- **GitHub:** fine-grained PAT — Contents, Issues, Pull requests read/write + Actions/Metadata read (+ Workflows read/write only while editing workflows). GitHub App is best for teams (1 h installation tokens). Classic PAT: `repo` (+ `workflow` when needed).
- Store in host env or `chmod 600 .env`; `.env` in `.gitignore`; never in repo, history or CI logs; don't pass into agent containers unless needed.
- **Check:** API call reads one file **and** test git separately — a working API call does not prove git works.
- GitLab job token can't always read linked issues → add read-only masked CI variable `GITLAB_TRACE_TOKEN`. The example jobs fail rather than skip linked issues.

## Branch protection

- **GitLab:** Settings → Repository → protect `main`, allowed to push **No one**, allowed to merge **Maintainers**; Settings → Merge requests → Merge checks → **Pipelines must succeed**; approvals per plan (Free: restrict merge to owner); CODEOWNERS needs Premium.
- **GitHub:** branch protection/ruleset on `main`: require PR, require status checks `lint`, `contract`, `traceability`, require approvals + dismiss stale, require Code Owners review; enable **Do not allow bypassing the above settings**. GitHub counts a *skipped* required check as acceptable → make sure no required check is skipped on a PR. Free plan: protection/CODEOWNERS on public repos only (private needs Pro/Team/Enterprise).

## Setup checklist (10 steps)

1. Create the agent token (expiry, repo-limited, least privilege).
2. Test the token: API reads one file; git tested separately.
3. Copy shared rules: `AGENTS.md` + `docs/rules/{cod,uaep,cto7}.md`.
4. Add `docs/roadmap.md` (stages TOML) + one `docs/specs/` file per stage.
5. Add issue + MR/PR + milestone-close templates at the platform paths (GitHub issue template gets front matter).
6. Add `docs/templates/adr.md`, `docs/adr/`, `docs/handoffs/`, `CODEOWNERS`.
7. Add `scripts/check.sh`, `scripts/trace_check.py`, `tests/contract.sh`, `tests/trace_check_test.sh`.
8. Add the CI file (`.gitlab-ci.yml` or `.github/workflows/agent-checks.yml`); optional drift job only after `trace_drift.py` exists; GitLab optional `GITLAB_TRACE_TOKEN`.
9. Commit everything on a setup branch and open an MR/PR into `main` — **owner merges**.
10. Apply protection settings, create one milestone per stage + labels, run the acceptance checks.

## API batch commits (no git needed)

- **GitLab:** one `POST /projects/:id/repository/commits` with `branch`, `start_branch`, `commit_message`, `actions: [{action: create|update|delete, file_path, content}]` (optional `last_commit_id`).
- **GitHub:** `GET /git/ref/heads/main` → `GET /git/commits/<parent>` → `POST /git/trees` with `base_tree` + `tree` entries (`mode: "100644"`, `type: "blob"`, `content`; delete = `sha: null`) → `POST /git/commits` (`message`, `tree`, `parents`) → `POST /git/refs` or `PATCH` with `force: false`. **Always include `base_tree`** or omitted files are deleted. Re-fetch and reapply if branch moved.
- Never push directly to `main`.

## Acceptance checks (evidence required)

- Each agent CLI follows `AGENTS.md` + `docs/rules/`.
- Templates appear on the platform and contain the three shared blocks.
- Each stage has exactly one milestone; re-running setup creates no duplicates.
- `sh scripts/check.sh all` passes locally with 0 skips.
- Valid MR/PR passes `lint`, `contract`, `traceability`.
- MR/PR missing traceability block fails with 21; closing an issue with an invalid block fails.
- Editing the description and rerunning CI turns it green.
- Milestone-close with a PENDING layer fails with 26.
- Agent cannot push to `main`; failing MR/PR cannot be merged; missing approval blocks merge where enforceable.
- API batch commit of several files = one commit on a branch, unrelated files kept.
- No token in repo, history or CI logs.

On failure: record the failing command + output, root cause, a different approach, re-validate; **escalate to the owner after 2 attempts**. After merge: store the lesson (or queue it offline) + leave a handoff with commit, MR/PR, CI run, test results.

## Known gaps to check on any repo using the kit

Verify these before claiming the repo is protected (reported for the source repo, not verified here):

- "Merge only if pipeline succeeds" / required status checks may be **off** → a failed check doesn't block merges.
- `scripts/trace_drift.py` and the chain view board (`runs/roadmap-chain.json` + HTML showing stage → milestone → issue → MR/PR → commit, orphan/14-day flags, gate panel bound to 127.0.0.1) are specified but **not built** yet; remove the `drift` job from CI until the script exists.
- Some repos in a bundle may have **no CI or templates yet** — check each repo individually.
- Free-plan limits: GitLab Free cannot require approvals; GitHub Free private repos lack branch protection.
- Risks: fine-grained GitLab PAT may be refused by git over HTTPS; CI may not read linked issues without `GITLAB_TRACE_TOKEN`; rules and templates drift between repos (keep one source + version recorded); agents editing CI/validator to weaken checks (put them under owner review); pin third-party actions to reviewed versions/SHAs.

## Standing rules

- Never push to `main`; the **owner** merges and publishes.
- Never weaken a check, skip a required layer, or edit validator/CI to make something pass.
- Skip is not a pass; missing required file/tool fails; placeholder values fail validation.
- Record the planning tier honestly (`full` needs a real planning review ID).
- Re-run the validator locally on filled templates before opening an MR/PR.

## Proof

A changed repo with: the files listed above present, `sh scripts/check.sh all` → exit 0 with 0 skips, CI run link showing `lint` + `contract` + `traceability`, branch protection screenshot/setting, and a filled template that passes the validator.
