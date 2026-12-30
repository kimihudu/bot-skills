#!/bin/sh
# Tests for scripts/trace_check.py: one case per exit code (0, 2, 21-26).
set -eu
cd "$(dirname "$0")/.."

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

python3 - "$TMP" <<'PY'
import hashlib
import pathlib
import subprocess
import sys

tmp = pathlib.Path(sys.argv[1])
(tmp / "docs/specs").mkdir(parents=True)
(tmp / "docs").mkdir(exist_ok=True)

roadmap = tmp / "docs/roadmap.md"
roadmap.write_text("""# Roadmap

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
""")

spec = tmp / "docs/specs/app.md"
spec.write_text("# App\n\n## Other\n\nSomething else.\n\n## Login\n\nUsers sign in with email.\n")
login_section = "## Login\n\nUsers sign in with email.\n"
hash_ok = hashlib.sha256(login_section.encode()).hexdigest()

base = f"""<!-- block:traceability -->
Roadmap-Stage: S1
Spec: docs/specs/app.md#login
Spec-Hash: sha256:{hash_ok}
<!-- /block:traceability -->

<!-- block:uaep -->
UAEP-01-Understand: login goal and acceptance
UAEP-02-Assess: small, low risk
UAEP-03-Plan: one step; tier: short
UAEP-04-Execute: branch fix/login; rollback revert commit
UAEP-05-Validate: T1 python3 -m unittest
UAEP-06-Recover: not needed
UAEP-07-Learn: memory domain=test key=login
UAEP-08-Handoff: issue and PR links
UAEP-10: UAEP done != CTO PASS
<!-- /block:uaep -->

<!-- block:cto7 -->
L1-Shape: required | proof: app/login.py | result: PASS
L2-Static: required | proof: sh scripts/check.sh lint | result: PASS
L3-Testing: required | proof: T1 python3 -m unittest | result: PASS
L4-Formal: N/A: no formal model for a login form
L5-Runtime: required | proof: python3 app.py ran login | result: PASS
L6-Feedback: required | proof: CI run 123 | result: PASS
L7-Judgment: required | proof: owner review | result: PASS
<!-- /block:cto7 -->
"""

summary = """
Milestone-Close: S1

<!-- block:uaep-summary -->
CEDP-Run-ID: CEDP-42
UAEP-Summary: steps 01 to 08 completed across S1
Learn-Stored: memory domain=test key=login
Handoff-Doc: docs/handoffs/S1-2026-12-30.md
<!-- /block:uaep-summary -->
"""

cases = []


def add(name, text, code, extra_args=None):
    cases.append((name, text, code, extra_args))


add("valid description", base, 0)
add("missing traceability block", base.split("<!-- /block:traceability -->")[1], 21)
add("placeholder stage", base.replace("Roadmap-Stage: S1", "Roadmap-Stage: <stage>"), 21)
add("placeholder spec hash", base.replace(f"sha256:{hash_ok}", "sha256:<64-hex-chars>"), 21)
add("unknown stage", base.replace("Roadmap-Stage: S1", "Roadmap-Stage: S9"), 22)
add("spec without anchor", base.replace("docs/specs/app.md#login", "docs/specs/app.md"), 22)
add("spec heading missing", base.replace("docs/specs/app.md#login", "docs/specs/app.md#nope"), 22)
add("spec file missing", base.replace("docs/specs/app.md#login", "docs/specs/nope.md#login"), 22)
add("spec drift", base.replace(f"sha256:{hash_ok}", "sha256:" + "0" * 64), 23)
add("missing uaep-05", base.replace("UAEP-05-Validate: T1 python3 -m unittest\n", ""), 24)
add("placeholder uaep step", base.replace(
    "UAEP-01-Understand: login goal and acceptance",
    "UAEP-01-Understand: <objective, constraints, acceptance>"), 24)
add("missing uaep block", base.split("<!-- block:uaep -->")[0] + base.split("<!-- /block:uaep -->")[1], 24)
add("L3 marked n/a", base.replace(
    "L3-Testing: required | proof: T1 python3 -m unittest | result: PASS",
    "L3-Testing: N/A: no tests"), 25)
add("L4 n/a without reason", base.replace(
    "L4-Formal: N/A: no formal model for a login form", "L4-Formal: N/A: <reason>"), 25)
add("placeholder proof", base.replace(
    "L2-Static: required | proof: sh scripts/check.sh lint | result: PASS",
    "L2-Static: required | proof: <lint command> | result: PASS"), 25)
add("missing cto7 block", base.split("<!-- block:cto7 -->")[0], 25)
add("milestone close with pending layer", summary + base.replace(
    "L6-Feedback: required | proof: CI run 123 | result: PASS",
    "L6-Feedback: required | proof: CI run 123 | result: PENDING"), 26)
add("milestone close valid", summary + base, 0)
add("milestone close missing summary", base + "\nMilestone-Close: S1\n", 26)
add("milestone close L7 pass with L5 fail", summary + base.replace(
    "L5-Runtime: required | proof: python3 app.py ran login | result: PASS",
    "L5-Runtime: required | proof: python3 app.py ran login | result: FAIL"), 26)

failed = 0
for i, (name, text, want, extra) in enumerate(cases, 1):
    f = tmp / f"case{i}.md"
    f.write_text(text)
    args = [sys.executable, "scripts/trace_check.py",
            "--roadmap", str(roadmap), "--file", str(f), "--root", str(tmp)]
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != want:
        failed += 1
        print(f"FAIL [{name}]: wanted exit {want}, got {r.returncode} :: {r.stderr.strip()}")
    else:
        print(f"ok   [{name}] -> exit {want}")

# setup error: missing roadmap
f = tmp / "case_setup.md"
f.write_text(base)
r = subprocess.run([sys.executable, "scripts/trace_check.py",
                    "--roadmap", str(tmp / "nope.md"), "--file", str(f), "--root", str(tmp)],
                   capture_output=True, text=True)
if r.returncode != 2:
    failed += 1
    print(f"FAIL [missing roadmap]: wanted exit 2, got {r.returncode}")
else:
    print("ok   [missing roadmap] -> exit 2")

print(f"\n{len(cases) + 1 - failed}/{len(cases) + 1} cases passed")
sys.exit(1 if failed else 0)
PY
