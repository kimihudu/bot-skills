# GitLab / GitHub agent workflow kit (skill)

Source PRD: https://prd-gitlab-agent-workflow-kit-2lxn.pages.grok.bot/

Shared rules (COD, UAEP-10, CTO7), issue/MR/PR/milestone-close templates, traceability blocks
with Spec-Hash, `scripts/check.sh` + `scripts/trace_check.py` exit codes 0/2/21–26, CI snippets
(GitLab + GitHub), token setup, branch protection, 10-step setup checklist and acceptance checks.

- `SKILL.md` — the working skill (also installed in Hermes: `~/.hermes/skills/software-development/gitlab-agent-workflow-kit/`)
- `references/prd.md` — full PRD text (30.8 KB)

Reported gaps to verify on any repo: merge-on-pipeline-success may be off; drift check and board
chain view are specified but not built; some repos have no CI/templates yet.
