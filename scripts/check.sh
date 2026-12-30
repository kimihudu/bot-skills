#!/bin/sh
# Shared checks for the bot-skills repo: one script for local runs and CI.
# A missing required file or tool fails; a skip never counts as a pass.
set -eu

mode="${1:-all}"
case "$mode" in
  lint|contract|all) ;;
  *) echo "usage: sh scripts/check.sh [lint|contract|all]" >&2; exit 2 ;;
esac

cd "$(dirname "$0")/.."

required_files="
AGENTS.md
docs/rules/cod.md
docs/rules/uaep.md
docs/rules/cto7.md
docs/roadmap.md
docs/specs/jobs.md
docs/specs/workflow-kit.md
docs/templates/adr.md
scripts/trace_check.py
tests/contract.sh
tests/trace_check_test.sh
.github/ISSUE_TEMPLATE/task.md
.github/pull_request_template.md
.github/PULL_REQUEST_TEMPLATE/milestone-close.md
docs/templates/agent-checks.yml
"

check_required() {
  missing=0
  for f in $required_files; do
    if [ ! -f "$f" ]; then
      echo "FAIL missing required file: $f" >&2
      missing=1
    fi
  done
  [ "$missing" -eq 0 ] || exit 1
}

run_lint() {
  check_required
  if ! command -v shellcheck >/dev/null 2>&1; then
    echo "FAIL shellcheck is not installed (missing tool = fail)" >&2
    exit 1
  fi
  shellcheck scripts/check.sh scripts/*.sh tests/*.sh
  echo "lint: OK"
}

run_contract() {
  check_required
  python3 -m py_compile scripts/trace_check.py
  sh tests/contract.sh
  sh tests/trace_check_test.sh
  echo "contract: OK"
}

if [ "$mode" = "lint" ] || [ "$mode" = "all" ]; then run_lint; fi
if [ "$mode" = "contract" ] || [ "$mode" = "all" ]; then run_contract; fi
