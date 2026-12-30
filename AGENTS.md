# AGENTS.md — Happy Hands daily jobs repo

Entry point for every AI agent working in this repo, whatever vendor, CLI or model.
If your tool reads a different instruction file, add a short pointer to this file (do not fork the rules).

## Read the rules first

- `docs/rules/cod.md` — clarify first, challenge flawed plans, then do exactly what was asked. Save confirmed owner preferences.
- `docs/rules/uaep.md` — the 8-step work loop (01 Understand → 08 Handoff), plus `09 Order` and `10 Boundary`.
- `docs/rules/cto7.md` — the seven quality layers L1–L7 and what evidence counts.

## Where things live

- `docs/roadmap.md` — the single list of valid `Roadmap-Stage` values (TOML between `roadmap-stages` markers).
- `docs/specs/` — specs. Anchor a section as `docs/specs/<file>.md#<heading-slug>` (simple lowercase headings).
- `jobs/<job>/` — one folder per daily job: `REQUEST.md`, `SKILL.md`, `README.md`, script, `reports/<date>/`.
- `jobs.json` — machine-readable job index (id, callout, what, latest report path).
- `routines.csv` — run frequency per job.
- `runs.jsonl` — run log written by `scripts/log_run.py` (which rebuilds the job board).
- `index.html` — job board built by `scripts/build_index.py`; `graph/index.html` — live graph.
- `docs/adr/` — decision records (template `docs/templates/adr.md`).
- `docs/handoffs/` — handoff notes.

## Every issue and MR/PR carries its evidence

Templates are in `.github/ISSUE_TEMPLATE/task.md`, `.github/pull_request_template.md` and
`.github/PULL_REQUEST_TEMPLATE/milestone-close.md`. Fill the machine-checked blocks:

- `<!-- block:traceability -->` — `Roadmap-Stage`, `Spec`, `Spec-Hash`
- `<!-- block:uaep -->` — `UAEP-01-Understand` … `UAEP-08-Handoff` (and `UAEP-10: UAEP done != CTO PASS`)
- `<!-- block:cto7 -->` — `L1-Shape` … `L7-Judgment` with proof and result
- `<!-- block:uaep-summary -->` — milestone-close only (`CEDP-Run-ID`, `UAEP-Summary`, `Learn-Stored`, `Handoff-Doc`)

Validate before opening or updating an MR/PR:

```bash
python3 scripts/trace_check.py --roadmap docs/roadmap.md --file <description.md>
```

Exit `0` = valid. `21`–`26` name the missing or invalid evidence (see `docs/rules/uaep.md`).
CI runs the same validator on the PR description and on every issue it closes.

## Checks

```bash
sh scripts/check.sh all      # lint + contract; 0 skips required
```

- A missing required file or tool **fails** the check. A skip never counts as a pass.
- Commit to a branch, open an MR/PR, and let the **owner** merge. Never push to `main`.
- Never commit secrets: `.env` is ignored; tokens live in `~/.hermes/.env` or a secret store.

## Planning tiers

- **full** — milestone start, architecture, risky or irreversible changes: record the planning review ID in `UAEP-03-Plan`.
- **short** — normal scoped tasks.
- **none** — pure docs, comments or typo edits. The validator still expects all three blocks, filled briefly.

## Boundary

**UAEP done != CTO PASS.** `L3`, `L5` and `L6` may never be N/A. `L7 Judgment` cannot override a FAIL in L1–L6.

## Speed practices

- **Ground once per session** — load the rules and project context once; pass a summary to sub-agents.
- **Match ceremony to risk** — full planning review only for milestones and risky changes.
- **Work locally and batch** — edit a local copy, run the checks, send one commit with all changed files.
- **One MR or PR per change** — group related edits; avoid a series of tiny PRs.
- **Run independent work in parallel** — one owner per file; sequence work that touches the same files.
- **Keep going offline** — if a planning or memory service is down, use the committed rules and queue lessons.

## Proof

"Done" needs a file, link, test output or screenshot. If something could not be checked, write
`Not checked` and why. Never edit the live site, GBP, prices or product data from a job.
