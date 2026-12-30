
# PRD: Agent Workflow Cookbook for GitLab and GitHub

A reusable recipe for setting up any AI agent, from any vendor or CLI, to work on a GitLab or GitHub repo with the same rules, templates and CI checks.

## 1\. Problem and goal

AI agents tend to drift from the plan, skip steps, say "done" without proof, and lose time editing files one at a time through slow APIs.

**Goal:** one small set of files and settings that makes any agent work the same reliable way. Every issue, merge request (MR, GitLab) and pull request (PR, GitHub) links back to the roadmap and spec and carries its evidence. CI blocks the change when that evidence is missing. The rules, validator and tests are shared by both platforms; only the template paths, CI configuration, protection settings and tokens differ.

UserRoleOwnerApproves every merge or publish. Reads the proof in the MR or PR and makes the final decision.Lead agentSplits work into issues, each tied to a roadmap stage and a spec section, and gives each worker its own files.Worker agentsAny vendor or CLI. Read `AGENTS.md`, fill in the templates, run the checks locally and open an MR or PR.Reviewer agentRuns the checks first, then reviews the change against the acceptance criteria and the evidence.

## 2\. Prerequisites

- A GitLab or GitHub repo with a default branch (called `main` below), and permission for the owner to change its settings.
- Python 3.11 or later (standard library only), Bash and ShellCheck on the agent's machine.
- The files listed below, copied once. Git is optional: agents can also download an archive and commit through the platform API.
- A place outside the repo to keep tokens, such as an environment variable or a secret store.
- A memory service is optional. Without one, keep lessons in the repo.

ComponentBoth platformsGitLabGitHubRules`AGENTS.md`, `docs/rules/`Same filesSame filesIssue templateSame content`.gitlab/issue_templates/Default.md``.github/ISSUE_TEMPLATE/task.md`, with YAML front matterMR or PR templateSame content`.gitlab/merge_request_templates/Default.md``.github/pull_request_template.md`Milestone-close templateSame content`.gitlab/merge_request_templates/Milestone-Close.md``.github/PULL_REQUEST_TEMPLATE/milestone-close.md`Roadmap and specs`docs/roadmap.md`, `docs/specs/`Same filesSame filesCI`scripts/check.sh`, `scripts/trace_check.py`, `tests/``.gitlab-ci.yml``.github/workflows/agent-checks.yml`Decisions and handoffs`docs/adr/`, `docs/handoffs/`, `docs/templates/`Same filesSame filesCode ownersSame rules file`CODEOWNERS` (paid tiers)`.github/CODEOWNERS`

## 3\. Set up access

Create the agent token first, give it an expiry date, and limit it to the target repo where possible. Give the agent only enough rights to push branches and open issues and MRs or PRs. Only the owner merges.

### GitLab tokens

OptionAvailabilityUseFine-grained personal access tokenFreePreferred. Grant Code Download and Code Push, Merge requests read and write, Issues read and write, and Pipelines read. The API may work while git over HTTPS still refuses the token; if so, download an archive and use API batch commits.Classic personal access tokenFreeScopes `api` and `write_repository` allow plain git clone, pull and push, plus the API. It reaches every project the user can reach.Deploy tokenFreeOne project, for git only. Use `read_repository` to pull or `write_repository` to push. It has its own username. Handle issues and MRs separately.Project or group access tokenGitLab.com: Premium or UltimateA bot identity limited to a project or group.

### GitHub tokens

OptionAvailabilityUseFine-grained personal access tokenFreePreferred for one agent. Choose one resource owner and selected repos. Grant Contents, Issues and Pull requests read and write, and Actions and Metadata read. Add Workflows read and write only while the owner or agent installs or changes workflow files.GitHub AppFreeBest for a team or automation. Install it on selected repos with the same repository permissions. Its installation tokens expire after 1 hour and work for the API and git over HTTPS.Classic personal access tokenFreeScope `repo`, plus `workflow` only when changing workflow files. Broader than needed for most agents.

Store the token in the host environment or a `chmod 600``.env` file. Add `.env` to `.gitignore`, never commit tokens, and never pass them into agent containers unless the task needs them.

**Check:** call the platform API with the token and read one file. Try git separately; do not assume that a working API call means git will work.

## 4\. Add the shared rules and templates

These files are the same on GitLab and GitHub.

### 4.1 Rule layer

`AGENTS.md` is the entry point for every agent, regardless of CLI or model. If a particular agent reads a different instruction file, add that file with a short pointer to `AGENTS.md`.

FilePurpose`docs/rules/cod.md`Clarify first, challenge flawed plans, then do exactly what was asked. Save confirmed owner preferences.`docs/rules/uaep.md`The 8-step work loop: 01 Understand, 02 Assess, 03 Plan, 04 Execute, 05 Validate, 06 Recover, 07 Learn, 08 Handoff. Also 09 Order (run 01 to 08 in sequence) and 10 Boundary.`docs/rules/cto7.md`Seven quality layers: L1 Shape, L2 Static, L3 Testing, L4 Formal, L5 Runtime, L6 Feedback, L7 Judgment.

The **UAEP-10 boundary** means finishing the 8 steps does not prove quality. L3, L5 and L6 may never be N/A, and L7 Judgment cannot override a FAIL in L1–L6.

Match the planning effort to the risk, and record this choice in a decision record:

TierWhenRequiredFullMilestone starts, architecture changes, risky or irreversible changesFull planning review comparing options and risks (for example Gatefinder and a CEDP deliberation, or an equivalent approved decision record). Record its ID in `UAEP-03-Plan`.ShortNormal scoped tasksShort UAEP 01–08 checklist and CTO7 proof block in the issue and MR or PR.NonePure docs, comments or typo editsNo planning review. Still keep to the exact scope. The validator still expects all three blocks, filled briefly.

**Check:** each rule file exists and is linked from `AGENTS.md`.

### 4.2 Roadmap and traceability

Put one stage list in `docs/roadmap.md`. It is the single source of valid `Roadmap-Stage` values. Create one platform milestone for each stage and write the specs in `docs/specs/`.

````
<!-- roadmap-stages:start -->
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
<!-- roadmap-stages:end -->
````

- **Spec anchor:**`Spec` is `<repo path>#<heading slug>`, for example `docs/specs/app.md#login`. Use simple lowercase headings so GitLab and GitHub produce the same anchor.
- **Spec-Hash:**`sha256:` followed by the SHA-256 of the spec section, from its heading to the next heading of the same or higher level, with line endings normalized to LF, trailing blank lines removed and one final LF. Always record it. If the field is omitted, the validator does not detect later changes to the spec.
- **Blocks:** wrap machine-checked fields in `<!-- block:<name> -->` and `<!-- /block:<name> -->`, with one `Key: Value` per line. Use `traceability`, `uaep`, `cto7` and, for milestone closes, `uaep-summary`.

Example of a filled traceability block:

```
<!-- block:traceability -->
Roadmap-Stage: S1
Spec: docs/specs/app.md#login
Spec-Hash: sha256:58865a5b7cfda42fc8ef0d2eba3b9a306ff930b566cfb1fb5a38af38bb839f5c
<!-- /block:traceability -->
```

This example hash is for a spec section containing only the heading `# Login`, a blank line, and `Users sign in with email.` Recompute it for your own spec.

### 4.3 Issue and change templates

Use the same content on both platforms, at the paths in section 2. GitHub only shows templates that are on the default branch. On GitHub, the milestone-close template is selected with `?template=milestone-close.md` in the new PR URL, or copied by the agent when it opens the PR.

For GitHub, add this front matter at the top of the issue template only:

```
---
name: Agent task
about: Define a task with its spec and evidence requirements
title: ""
labels: []
---
```

**Issue template** (fill in every layer before closing the issue):

```
<!-- block:traceability -->
Roadmap-Stage: <stage>
Spec: docs/specs/<file>.md#<heading-slug>
Spec-Hash: sha256:<64-hex-chars>
<!-- /block:traceability -->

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

<!-- block:cto7 -->
L1-Shape: required | proof: <modular path, no dead code> | result: PENDING
L2-Static: required | proof: <lint command> | result: PENDING
L3-Testing: required | proof: <test IDs and command> | result: PENDING
L4-Formal: N/A: <reason>
L5-Runtime: required | proof: <runtime command or log> | result: PENDING
L6-Feedback: required | proof: <CI run or board signal> | result: PENDING
L7-Judgment: required | proof: owner review | result: PENDING
<!-- /block:cto7 -->

## 1. Goal

## 2. File tree

## 3. Proposed code

## 4. Contract

## 5. Acceptance

## 6. Test IDs

## 7. Dependencies and time estimate

## 8. Checklists

### Definition of Ready
- [ ] Stage and spec anchor verified
- [ ] UAEP tier chosen and recorded
- [ ] CTO7 proof commands defined

### Recover
1. Failing command and output:
2. Root cause:
3. Different approach tried:
4. Re-validation result:
5. Attempt count: __ / 2
6. Rollback:

### Handoff
- [ ] Commit, MR or PR link, CI run and test results recorded

### Definition of Done
- [ ] `sh scripts/check.sh all` passed with 0 skips
- [ ] Every required CTO7 layer has evidence
- [ ] Lesson stored, or queued if the memory service is offline
```

**MR or PR template:** copy the same three blocks, then add:

```
Closes #<issue-number>

## Summary

## Verification
- [ ] `sh scripts/check.sh all` passed with 0 skips
- [ ] Traceability check passed
- [ ] Evidence filled in before merge
```

**Milestone-close template:** start with `Milestone-Close: <stage>`, add the same three blocks and this summary block, then a seven-row scorecard with the columns Layer, Status and Evidence.

```
<!-- block:uaep-summary -->
CEDP-Run-ID: <planning review ID from milestone start>
UAEP-Summary: <completion summary of steps 01 to 08 across the milestone>
Learn-Stored: <memory key or queued path>
Handoff-Doc: docs/handoffs/<stage>-<YYYY-MM-DD>.md
<!-- /block:uaep-summary -->
```

Use the key `CEDP-Run-ID` as is when reusing the validator; store the ID of whichever planning review you used.

**Check:** run the validator locally on a filled copy of each template.

### 4.4 Decision records and milestone gate

Write one decision record per important decision in `docs/adr/ADR-NNNN-<title>.md`, using `docs/templates/adr.md`:

```
# ADR-NNNN: <short decision title>

- Date: YYYY-MM-DD
- Status: proposed | accepted | replaced by ADR-NNNN

## Context
## Decision
## Options considered
## Consequences and how to undo it
```

A milestone closes only through a milestone-close MR or PR. Every required CTO7 layer must be PASS or WARN with evidence; PENDING or FAIL blocks the close. L3, L5 and L6 may never be N/A, and L7 cannot override a FAIL in L1–L6. The planning review must have run before the milestone started. After the owner merges that change, close the milestone.

## 5\. Add the CI checks

### 5.1 Shared checks

Use one script, `scripts/check.sh`, both locally and in CI. A missing required file or tool fails the check; a skip never counts as a pass.

- `sh scripts/check.sh lint` checks required files and runs the project's linter, for example ShellCheck.
- `sh scripts/check.sh contract` checks required files and runs the project tests in `tests/contract.sh` and the validator tests in `tests/trace_check_test.sh`.
- `sh scripts/check.sh all` runs both.

`scripts/trace_check.py` validates the blocks. Run it locally with `python3 scripts/trace_check.py --roadmap docs/roadmap.md --file description.md`. A GitLab-specific CI mode reads MR data itself; the `--file` mode works on either platform, as shown below, so reuse it everywhere.

ExitMeaningWhat triggers it0ValidAll required blocks are valid.2Setup errorBad arguments; roadmap file missing or unreadable; API failure.21Traceability missingRoadmap-Stage or Spec missing, empty or a placeholder; a Spec-Hash that is present but a placeholder.22Stage or spec wrongUnknown Roadmap-Stage; Spec without an anchor; missing spec file or heading.23Spec driftRecorded Spec-Hash differs from the current spec section. The scheduled drift check uses the same code.24UAEP incompleteMissing UAEP block; any of UAEP-01 to UAEP-08 missing or a placeholder.25CTO7 invalidMissing CTO7 block or layer; invalid format; placeholder proof or reason; L3, L5 or L6 marked N/A.26Milestone gate failedMilestone close with a PENDING or FAIL layer, a missing or incomplete summary, or an unknown stage. Also any L7 PASS while L1–L6 contains a FAIL.

The examples below fetch the live MR or PR description, check it, and then check every issue named by `Closes`, `Fixes` or `Resolves` in the same repo. They need `curl`, `jq` and `python3`.

### 5.2 GitLab CI

Create `.gitlab-ci.yml`. MR pipelines run all three jobs; branch pushes run lint and contract unless an MR is already open.

```
stages: [check]

workflow:
  rules:
    - if: '$CI_PIPELINE_SOURCE == "schedule"'
    - if: '$CI_PIPELINE_SOURCE == "merge_request_event"'
    - if: '$CI_COMMIT_BRANCH && $CI_OPEN_MERGE_REQUESTS'
      when: never
    - if: '$CI_COMMIT_BRANCH'

lint:
  stage: check
  image: koalaman/shellcheck-alpine:stable
  rules:
    - if: '$CI_PIPELINE_SOURCE == "merge_request_event"'
    - if: '$CI_COMMIT_BRANCH'
  script:
    - sh scripts/check.sh lint

contract:
  stage: check
  image: python:3.12-alpine
  rules:
    - if: '$CI_PIPELINE_SOURCE == "merge_request_event"'
    - if: '$CI_COMMIT_BRANCH'
  script:
    - apk add --no-cache bash
    - sh scripts/check.sh contract

traceability:
  stage: check
  image: python:3.12-alpine
  rules:
    - if: '$CI_PIPELINE_SOURCE == "merge_request_event"'
  script:
    - apk add --no-cache bash curl jq
    - |
      bash -euo pipefail -c '
        api="$CI_API_V4_URL/projects/$CI_PROJECT_ID"
        if [ -n "${GITLAB_TRACE_TOKEN:-}" ]; then
          auth="PRIVATE-TOKEN: $GITLAB_TRACE_TOKEN"
        else
          auth="JOB-TOKEN: $CI_JOB_TOKEN"
        fi
        curl -fsS -H "$auth" "$api/merge_requests/$CI_MERGE_REQUEST_IID" | jq -r ".description // empty" > mr.md
        python3 scripts/trace_check.py --roadmap docs/roadmap.md --file mr.md
        ids=$(grep -oiE "(closes|fixes|resolves) #[0-9]+" mr.md | grep -oE "[0-9]+" || true)
        for id in $ids; do
          curl -fsS -H "$auth" "$api/issues/$id" | jq -r ".description // empty" > issue.md
          python3 scripts/trace_check.py --roadmap docs/roadmap.md --file issue.md
        done
      '

drift:
  stage: check
  image: python:3.12-alpine
  rules:
    - if: '$CI_PIPELINE_SOURCE == "schedule"'
  script:
    - python3 scripts/trace_drift.py
```

If the built-in job token cannot read MRs or issues, add a read-only masked CI/CD variable named `GITLAB_TRACE_TOKEN`. GitLab may not rerun a pipeline when only the MR description changes; start a new pipeline after editing the evidence.

Remove the `drift` job until the optional drift script exists. To schedule it, create a pipeline schedule under **Build → Pipeline schedules**.

### 5.3 GitHub Actions

Create `.github/workflows/agent-checks.yml`. Include `edited` so that changing a PR description reruns the check.

```
name: Agent checks

on:
  pull_request:
    types: [opened, edited, synchronize, reopened, ready_for_review]
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: sh scripts/check.sh lint

  contract:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: sh scripts/check.sh contract

  traceability:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    permissions:
      contents: read
      pull-requests: read
      issues: read
    env:
      GH_TOKEN: ${{ github.token }}
      REPO: ${{ github.repository }}
      PR: ${{ github.event.pull_request.number }}
    steps:
      - uses: actions/checkout@v4
      - run: |
          set -euo pipefail
          api="https://api.github.com/repos/$REPO"
          gh_get() { curl -fsS -H "Authorization: Bearer $GH_TOKEN" -H "Accept: application/vnd.github+json" "$api/$1"; }
          gh_get "pulls/$PR" | jq -r '.body // empty' > pr.md
          python3 scripts/trace_check.py --roadmap docs/roadmap.md --file pr.md
          ids=$(grep -oiE "(closes|fixes|resolves) #[0-9]+" pr.md | grep -oE "[0-9]+" || true)
          for id in $ids; do
            gh_get "issues/$id" | jq -r '.body // empty' > issue.md
            python3 scripts/trace_check.py --roadmap docs/roadmap.md --file issue.md
          done
```

The built-in `GITHUB_TOKEN` is enough for these read-only checks. The workflow passes only the PR number through the environment and fetches the text itself, so PR text is never inserted into a shell command. Stay with `pull_request`; do not switch to `pull_request_target` for this check.

For the optional drift check, create `.github/workflows/agent-drift.yml` with a `schedule` trigger. Example: `on: { schedule: [{ cron: "17 6 * * *" }] }`, then check out the repo and run `python3 scripts/trace_drift.py` with a token that can read issues. Scheduled workflows run only on the default branch.

If `scripts/check.sh lint` uses ShellCheck, confirm it is available on your GitHub runner or add an install step; use the same version where possible.

### 5.4 Optional drift check and monitoring board

- **Drift check:**`scripts/trace_drift.py` reads the platform's issues and exits 23 when an active roadmap stage has no issues or an open issue's Spec-Hash no longer matches the default branch. GitLab CI has `CI_API_V4_URL`; GitHub Actions has `api.github.com`. Keep the comparison logic shared and separate only the API calls.
- **Chain view:** a local script reads the roadmap, issues, MRs or PRs and commits from either platform, and writes `runs/roadmap-chain.json`. A single HTML page shows stage → milestone → issue → MR or PR → commit. It flags orphan issues, commits without an issue reference, and items not updated for 14 days.
- **Gate panel:** the same page reuses that data to show, per milestone, how many of the 8 UAEP steps are filled and the result of each CTO7 layer. Bind it to `127.0.0.1`.

## 6\. Protect the default branch

SettingGitLabGitHubBlock direct pushes**Settings → Repository**, protect `main`. Set **Allowed to push and merge** to **No one** and **Allowed to merge** to **Maintainers**.**Settings → Branches**, add a branch protection rule for `main` (or use a repository ruleset). Require a pull request before merging.Block failing CI**Settings → Merge requests → Merge checks**, select **Pipelines must succeed** ("merge only if pipeline succeeds").In the same rule, enable **Require status checks to pass before merging** and select `lint`, `contract` and `traceability`.ApprovalsOn Free, anyone with at least the Developer role can approve, but approvals are optional. Let only the owner be a Maintainer who can merge. Premium and Ultimate add required approval rules.Set **Require a number of approvals** and dismiss stale approvals when new commits are pushed. Use a separate identity for agents so the owner reviews their PRs.Code owners`CODEOWNERS` in the root, `docs/` or `.gitlab/`. Requires Premium or Ultimate. On Free, restrict who can merge instead.`.github/CODEOWNERS`. Enable **Require review from Code Owners**.Free-plan limitProtected branches are available on Free.On GitHub Free, branch protection and CODEOWNERS are available for public repos. Private repos need GitHub Pro, Team or Enterprise.

A `CODEOWNERS` file has the same basic syntax on both platforms. Replace `@owner` with the owner's username:

```
*                         @owner
/AGENTS.md                @owner
/docs/rules/              @owner
/scripts/                 @owner
```

On GitHub, administrators can bypass branch protection unless **Do not allow bypassing the above settings** is enabled. GitHub counts a skipped required check as acceptable, so make sure no required check is skipped on a PR. The `traceability` job above is skipped only on pushes to `main`.

## 7\. Apply the setup

### GitLab

1. 1.Clone the repo, or download `GET /projects/:id/repository/archive.tar.gz`.
2. 2.Add the shared files from sections 4 and 5.1, and the GitLab templates and `.gitlab-ci.yml`.
3. 3.Add the optional `GITLAB_TRACE_TOKEN` CI/CD variable.
4. 4.Create one milestone per roadmap stage and the labels you need, for example `type::bug` and `gate::passed`. Reuse any that already exist.
5. 5.Commit all files to a setup branch and open an MR into `main`. The owner merges it, which makes the templates and workflow available.
6. 6.Apply the GitLab protection settings in section 6.
7. 7.Run the acceptance checks in section 9.

### GitHub

1. 1.Clone the repo, or download its archive from the default branch.
2. 2.Add the shared files from sections 4 and 5.1, and the GitHub templates and workflow.
3. 3.No extra CI secret is needed for the pull request checks. Add a read-only secret only if the drift workflow needs one.
4. 4.Create one milestone per roadmap stage and the labels you need, for example `bug` and `gate-passed`. Reuse any that already exist.
5. 5.Commit all files to a setup branch and open a PR into `main`. The owner merges it, which makes the templates available.
6. 6.Apply the GitHub protection settings in section 6.
7. 7.Run the acceptance checks in section 9.

### Committing through the API

Work in a local copy and send all changed files as one commit. Never push directly to `main`.

**GitLab:** one call to `POST /projects/:id/repository/commits`. Include `start_branch` to create the new branch in the same call.

```
{
  "branch": "agent/12-login",
  "start_branch": "main",
  "commit_message": "Add login (#12)",
  "actions": [
    { "action": "create", "file_path": "docs/login.md", "content": "# Login
" },
    { "action": "update", "file_path": "README.md", "content": "Updated README
" },
    { "action": "delete", "file_path": "docs/old-login.md" }
  ]
}
```

If the branch already exists, omit `start_branch`. GitLab also accepts `last_commit_id` on a file action to reject the change if the file has changed.

**GitHub:** use the Git Data API under `https://api.github.com/repos/OWNER/REPO/git`:

1. 1.`GET /ref/heads/main` (or the working branch) to get the parent commit.
2. 2.`GET /commits/PARENT_SHA` to get the parent commit's tree.
3. 3.`POST /trees` with `base_tree` set to that tree and a `tree` array containing every change. For a new or changed file use \`{"path":"docs/login.md","mode":"100644","type":"blob","content":"# Login

"}`. To delete a file, set`"sha": null` instead of`content\`.

1. 1.`POST /commits` with `message`, the new `tree`, and `parents: [PARENT_SHA]`.
2. 2.Create a branch with `POST /refs` (`{"ref":"refs/heads/agent/12-login","sha":"NEW_COMMIT_SHA"}`), or update an existing one with `PATCH /refs/heads/BRANCH` and `"force": false`.

Always include `base_tree`; without it, files left out of the new tree are removed. If the branch moved during the update, fetch it again and reapply the change.

### Speed practices

PracticeHowGround once per sessionLoad the rules and project context once, and pass the summary to every sub-agent.Match ceremony to riskFull planning review only for milestones and risky changes.Work locally and batchEdit a local copy, run the checks, and send one commit with all changed files. Update many issues with one script.One MR or PR per changeGroup related edits; avoid a series of tiny MRs or PRs.Run independent work in parallelGive each file or task one owner. Sequence work that touches the same files.Keep going offlineIf the memory or planning service is down, use the committed rules and queue memory writes to a local JSONL file. Send them when the service returns. A full-tier task still records its planning review before risky work starts.

Record these practices in `AGENTS.md`.

## 8\. End-to-end workflow

Issue from templateStage, spec, UAEP, CTO7

PlanFull planning review for milestones and riskychanges

Branch and commitgit, or API batch commit

MR or PR with evidenceCloses #issue

CI gates

Reviewer agentChecks first, then diff

OAOwner approvalOnly the owner merges

Milestone-close MR or PR

exit 0

21–26: fix

after last issue

If a check fails, record the failing command, find the root cause, try a different approach, and escalate to the owner after 2 attempts. After merging, store the lesson (or queue it) and leave a handoff with the commit, MR or PR, CI run and test results.

## 9\. Acceptance checklist

After setup, run these tests. Close the test MRs or PRs without merging, or let the owner merge a valid one.

- ☐ An agent from each vendor or CLI you use follows `AGENTS.md` and the files in `docs/rules/`.
- ☐ The issue, change and milestone-close templates appear on the platform and contain the shared blocks.
- ☐ Each roadmap stage has exactly one milestone. Running the setup again creates no duplicate files, labels or milestones.
- ☐ `sh scripts/check.sh all` passes locally with 0 skips.
- ☐ A valid MR or PR passes `lint`, `contract` and `traceability`.
- ☐ An MR or PR with a missing traceability block fails with 21.
- ☐ An MR or PR that closes an issue with an invalid block fails.
- ☐ Editing the description to fix the blocks and rerunning CI turns the check green.
- ☐ A milestone-close MR or PR with a PENDING layer fails with 26.
- ☐ The agent cannot push to `main`, and a failing MR or PR cannot be merged.
- ☐ Where enforceable, a merge without the required approval is blocked.
- ☐ An API batch commit containing several files creates one commit on a branch and keeps unrelated files.
- ☐ No token is present in the repo, its history or the CI logs.

Targets after setup: 100% of merged MRs or PRs passed the trace check; zero issues or changes marked done without evidence; lower time per task and a lower rework rate than the baseline measured in the first weeks.

The kit should remain vendor-neutral (plain Markdown, shell and Python), idempotent to set up, free of secrets, and usable on free plans within the protection limits listed in section 6.

## 10\. Risks and open questions

Risk or questionSuggested handlingFine-grained GitLab tokens may be refused by git over HTTPSTest git separately during setup. Use API batch commits or a classic token.CI cannot read linked issuesOn GitLab, add the read-only trace token. The example jobs fail instead of skipping linked issues.GitHub Free private repos lack branch protectionGive agents a separate identity with limited rights and let only the owner merge, or use a paid plan.GitLab Free cannot require approvalsRestrict merging to the owner through protected branches.Templates and rules drift between reposKeep one source copy of the kit, record its version in each repo, and update repos through MRs or PRs.Too much ceremony on small tasksUse the short and none tiers, with brief entries.Planning or memory service is unavailableUse committed rules and queue memory writes.An agent edits the CI workflow or validator to weaken a checkPut rules, scripts and CI files under owner review, and have the reviewer agent read changes to those files.Script URLs and action versions changePin third-party GitHub Actions to reviewed versions or commit SHAs, and recheck platform docs when copying the kit.Should Spec-Hash be mandatory?Decide per team. Requiring it gives the best protection against stale issues.

## 11\. Official documentation

- [GitLab description templates](https://docs.gitlab.com/user/project/description_templates/)
- [GitLab Commits API](https://docs.gitlab.com/api/commits/)
- [GitLab protected branches](https://docs.gitlab.com/user/project/repository/branches/protected/)
- [GitLab merge checks: require a successful pipeline](https://docs.gitlab.com/user/project/merge_requests/auto_merge/)
- [GitLab approvals](https://docs.gitlab.com/user/project/merge_requests/approvals/)
- [GitLab CODEOWNERS](https://docs.gitlab.com/user/project/codeowners/)
- [GitLab deploy tokens](https://docs.gitlab.com/user/project/deploy_tokens/)
- [GitLab project access tokens](https://docs.gitlab.com/user/project/settings/project_access_tokens/)
- [GitLab group access tokens](https://docs.gitlab.com/user/group/settings/group_access_tokens/)
- [GitHub issue templates](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/about-issue-and-pull-request-templates)
- [GitHub pull request templates](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/creating-a-pull-request-template-for-your-repository)
- [GitHub Actions workflows](https://docs.github.com/en/actions/writing-workflows/about-workflows)
- [GitHub Actions events](https://docs.github.com/en/actions/writing-workflows/choosing-when-your-workflow-runs/events-that-trigger-workflows)
- [GitHub GITHUB\_TOKEN](https://docs.github.com/en/actions/security-for-github-actions/security-guides/automatic-token-authentication)
- [GitHub branch protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
- [GitHub CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
- [GitHub personal access tokens](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)
- [GitHub App installation tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/authenticating-as-a-github-app-installation)
- [GitHub Git trees API](https://docs.github.com/en/rest/git/trees)
- [GitHub Git commits API](https://docs.github.com/en/rest/git/commits)
- [GitHub Git references API](https://docs.github.com/en/rest/git/refs)
