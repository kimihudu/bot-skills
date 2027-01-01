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

Closes #<issue-number>

## Summary

## Verification
- [ ] `sh scripts/check.sh all` passed with 0 skips
- [ ] Traceability check passed
- [ ] Evidence filled in before merge
