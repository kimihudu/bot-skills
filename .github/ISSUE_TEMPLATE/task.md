---
name: Agent task
about: Define a task with its spec and evidence requirements
title: ""
labels: []
---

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
