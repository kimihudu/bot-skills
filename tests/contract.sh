#!/bin/sh
# Repository contract: required files, job registry, run log, routine, roadmap and templates.
set -eu
cd "$(dirname "$0")/.."

python3 - <<'PY'
import json
import pathlib
import sys
import tomllib

root = pathlib.Path(".").resolve()
errors = []


def fail(msg):
    errors.append(msg)


required = [
    "AGENTS.md", "docs/rules/cod.md", "docs/rules/uaep.md", "docs/rules/cto7.md",
    "docs/roadmap.md", "docs/specs/jobs.md", "docs/specs/workflow-kit.md",
    "docs/templates/adr.md", "scripts/trace_check.py", "scripts/check.sh",
    "tests/contract.sh", "tests/trace_check_test.sh",
    ".github/ISSUE_TEMPLATE/task.md", ".github/pull_request_template.md",
    ".github/PULL_REQUEST_TEMPLATE/milestone-close.md",
    "docs/templates/agent-checks.yml", ".github/CODEOWNERS",
]
for rel in required:
    if not (root / rel).is_file():
        fail(f"missing required file: {rel}")

# ---- jobs.json
try:
    cfg = json.loads((root / "jobs.json").read_text())
    jobs = cfg.get("jobs") or []
    if not jobs:
        fail("jobs.json has no jobs")
    seen = set()
    for j in jobs:
        for key in ("id", "name", "what"):
            if not j.get(key):
                fail(f"jobs.json job missing {key}: {j.get('id', '?')}")
        if j.get("id") in seen:
            fail(f"jobs.json duplicate id: {j.get('id')}")
        seen.add(j.get("id"))
        rep = j.get("report") or ""
        if rep and not (root / rep).is_file():
            fail(f"jobs.json report missing for {j.get('id')}: {rep}")
except (OSError, json.JSONDecodeError) as exc:
    fail(f"jobs.json invalid: {exc}")

# ---- runs.jsonl
try:
    lines = [l for l in (root / "runs.jsonl").read_text().splitlines() if l.strip()]
    allowed = {"done", "failed", "needs_approval"}
    for i, line in enumerate(lines, 1):
        try:
            r = json.loads(line)
        except json.JSONDecodeError as exc:
            fail(f"runs.jsonl line {i} invalid JSON: {exc}")
            continue
        for key in ("time", "bot", "task", "result", "proof"):
            if key not in r:
                fail(f"runs.jsonl line {i} missing {key}")
        if r.get("result") not in allowed:
            fail(f"runs.jsonl line {i} bad result: {r.get('result')}")
        if r.get("result") == "done" and not str(r.get("proof", "")).strip():
            fail(f"runs.jsonl line {i} done without proof")
except OSError as exc:
    fail(f"runs.jsonl unreadable: {exc}")

# ---- routines.csv
try:
    rows = (root / "routines.csv").read_text().splitlines()
    if not rows or not rows[0].startswith("name,runs_per_day"):
        fail("routines.csv missing header name,runs_per_day")
    for i, row in enumerate(rows[1:], 2):
        if not row.strip():
            continue
        parts = row.split(",")
        if len(parts) < 2 or not parts[0].strip():
            fail(f"routines.csv line {i} malformed")
            continue
        try:
            float(parts[1])
        except ValueError:
            fail(f"routines.csv line {i} runs_per_day not a number: {parts[1]!r}")
except OSError as exc:
    fail(f"routines.csv unreadable: {exc}")

# ---- roadmap + specs
import re

try:
    raw = (root / "docs/roadmap.md").read_text()
    m = re.search(r"<!--\s*roadmap-stages:start\s*-->(.*?)<!--\s*roadmap-stages:end\s*-->", raw, re.S)
    if not m:
        fail("docs/roadmap.md missing roadmap-stages block")
    else:
        fm = re.search(r"```toml\s*\n(.*?)```", m.group(1), re.S)
        if not fm:
            fail("docs/roadmap.md missing ```toml block")
        else:
            data = tomllib.loads(fm.group(1))
            stages = data.get("stages") or []
            ids = [s.get("id") for s in stages]
            if len(ids) != len(set(ids)):
                fail("docs/roadmap.md duplicate stage ids")
            for s in stages:
                if not s.get("id") or not s.get("milestone"):
                    fail(f"docs/roadmap.md stage missing id/milestone: {s}")
                doc = s.get("spec_doc")
                if not doc or not (root / doc).is_file():
                    fail(f"docs/roadmap.md stage {s.get('id')} spec_doc missing: {doc}")
except OSError as exc:
    fail(f"docs/roadmap.md unreadable: {exc}")

# ---- templates carry the shared blocks
def blocks_in(rel):
    text = (root / rel).read_text()
    return {name: (f"<!-- block:{name} -->" in text and f"<!-- /block:{name} -->" in text)
            for name in ("traceability", "uaep", "cto7", "uaep-summary")}

for rel, wanted in (
    (".github/ISSUE_TEMPLATE/task.md", ("traceability", "uaep", "cto7")),
    (".github/pull_request_template.md", ("traceability", "uaep", "cto7")),
    (".github/PULL_REQUEST_TEMPLATE/milestone-close.md",
     ("traceability", "uaep", "cto7", "uaep-summary")),
):
    try:
        have = blocks_in(rel)
        for name in wanted:
            if not have.get(name):
                fail(f"{rel} missing block:{name}")
    except OSError as exc:
        fail(f"{rel} unreadable: {exc}")

if errors:
    for e in errors:
        print("FAIL", e, file=sys.stderr)
    sys.exit(1)
print("contract: jobs/run log/routine/roadmap/templates OK")
PY
