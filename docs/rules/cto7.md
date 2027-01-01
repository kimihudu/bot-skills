# CTO7 — seven quality layers

Every issue and MR/PR fills the `<!-- block:cto7 -->` block. A layer is a line:

```
L3-Testing: required | proof: <test IDs and command> | result: PENDING
L4-Formal: N/A: <reason>
```

- `result` is one of `PENDING`, `PASS`, `WARN`, `FAIL` (case-insensitive).
- `proof` must say what was run or produced — placeholders and empty values fail (exit 25).
- `N/A` is written `N/A: <reason>` with a real reason. Only `L4` may be N/A.

## The layers

| Layer | Name | Proof means | May be N/A? |
|---|---|---|---|
| `L1-Shape` | Shape | modular path, no dead code, files in the right place | no |
| `L2-Static` | Static | lint / syntax / compile command (e.g. `sh scripts/check.sh lint`, `py_compile`) | no |
| `L3-Testing` | Testing | test IDs and the command that ran them (`sh scripts/check.sh contract`) | **never** |
| `L4-Formal` | Formal | a formal check, or `N/A: <reason>` (e.g. no formal spec/tool for this change) | yes, with a reason |
| `L5-Runtime` | Runtime | runtime command or log showing the change actually runs (job run, script output) | **never** |
| `L6-Feedback` | Feedback | CI run link or board signal (commit → workflow run, report on the job board) | **never** |
| `L7-Judgment` | Judgment | owner review / final decision | no |

## Rules

1. **UAEP done != CTO PASS.** Finishing UAEP-01…08 does not prove quality; CTO7 does.
2. `L3`, `L5`, `L6` may **never** be N/A — a change that cannot show tests, runtime and feedback
   is not done.
3. `L7 Judgment` **cannot override a FAIL** in L1–L6.
4. A **milestone close** passes only when every required layer is `PASS` or `WARN` **with evidence**.
   `PENDING` or `FAIL` blocks the close (exit 26).
5. An `L7 PASS` while any of L1–L6 is `FAIL` fails the milestone gate (exit 26).
6. Skips are not passes; a missing required file or tool is a failure.

## Result value meaning

- `PASS` — evidence proves the layer.
- `WARN` — acceptable only with a stated limitation; allowed at a milestone close.
- `PENDING` — not run yet; allowed on an open issue / draft MR, **blocks** a milestone close.
- `FAIL` — evidence contradicts the claim; blocks merge and milestone close.
