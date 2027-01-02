#!/usr/bin/env python3
"""Automated loop-written harness — see REQUEST.md.

Hill-climbing loop over a harness file (the Hermes callout router):

    h0 --(frozen exec model on held-out exam Q)--> failures F (sanitised)
       --(small editor model, never sees Q)------> k=8 candidate edits
       --(frozen exec model on Q for each)------> scores
       --(strict hill-climb)---------------------> promote best or keep current
       ... repeat up to N rounds / convergence.

Usage:
    python3 jobs/harness-loop/loop.py --self-check
    python3 jobs/harness-loop/loop.py --config jobs/harness-loop/config.json \
        --out jobs/harness-loop/reports

Stdlib only. Auth: ~/.hermes/auth.json (Nous provider agent_key) or NOUS_API_KEY env var.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class LoopError(Exception):
    pass


# --------------------------------------------------------------------------- io / config

def resolve(path: str | Path) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_auth(cfg: dict) -> tuple[str, str]:
    """Return (base_url, api_key) without ever printing the key."""
    base = cfg.get("api_base") or "https://inference-api.nousresearch.com/v1"
    env_key = os.environ.get("NOUS_API_KEY") or os.environ.get("OPENROUTER_API_KEY")
    auth_path = Path(os.path.expanduser(cfg.get("auth_json", "~/.hermes/auth.json")))
    if auth_path.exists():
        try:
            providers = json.loads(auth_path.read_text(encoding="utf-8")).get("providers", {})
            nous = providers.get("nous", {})
            key = nous.get("agent_key") or nous.get("access_token")
            base = cfg.get("api_base") or nous.get("inference_base_url") or base
            if key:
                return base.rstrip("/"), key
        except Exception as exc:  # pragma: no cover - defensive
            raise LoopError(f"could not read auth file {auth_path}: {exc}") from exc
    if env_key:
        return base.rstrip("/"), env_key
    raise LoopError("no API key: expected ~/.hermes/auth.json (providers.nous.agent_key) or NOUS_API_KEY")


def chat(cfg: dict, auth: tuple[str, str], model: str, system: str, user: str,
         max_tokens: int) -> tuple[str, dict]:
    """One chat completion. Returns (content, usage dict incl. cost). Retries 429/5xx once."""
    base, key = auth
    payload = {
        "model": model,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "max_tokens": max_tokens,
        "temperature": cfg.get("temperature", 0),
    }
    body = json.dumps(payload).encode("utf-8")
    last: Exception | None = None
    for attempt in (1, 2):
        req = urllib.request.Request(
            base + "/chat/completions", data=body,
            headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=int(cfg.get("timeout_s", 180))) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            choice = (data.get("choices") or [{}])[0]
            content = ((choice.get("message") or {}).get("content") or "")
            usage = data.get("usage") or {}
            return content, usage, choice.get("finish_reason")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:300]
            last = LoopError(f"model {model} HTTP {exc.code}: {detail}")
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise last
            time.sleep(3)
        except urllib.error.URLError as exc:
            last = LoopError(f"model {model} network error: {exc}")
            if attempt == 2:
                raise last
            time.sleep(3)
    raise last or LoopError("model call failed")


def add_usage(totals: dict, usage: dict) -> None:
    totals["calls"] = totals.get("calls", 0) + 1
    totals["prompt_tokens"] = totals.get("prompt_tokens", 0) + int(usage.get("prompt_tokens") or 0)
    totals["completion_tokens"] = totals.get("completion_tokens", 0) + int(usage.get("completion_tokens") or 0)
    totals["cost_usd"] = round(totals.get("cost_usd", 0.0) + float(usage.get("cost") or 0.0), 8)


# --------------------------------------------------------------------------- parsing / grading

def parse_json_blob(text: str):
    """Extract the first JSON array/object from a model reply (fenced or in prose)."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("empty reply")
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    candidates = [fence.group(1).strip(), text.strip()] if fence else [text.strip()]
    for cand in candidates:
        try:
            return json.loads(cand)
        except Exception:
            pass
    dec = json.JSONDecoder()
    for idx, ch in enumerate(text):
        if ch in "[{":
            try:
                value, _ = dec.raw_decode(text[idx:])
                return value
            except Exception:
                continue
    raise ValueError("no JSON array/object found")


def parse_answer_array(text: str) -> list:
    """Strict answer parser: a truncated/malformed array is an error, never a partial credit."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("empty reply")
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    cands = ([fence.group(1).strip()] if fence else []) + [text.strip()]
    for cand in cands:
        try:
            value = json.loads(cand)
        except Exception:
            continue
        if isinstance(value, list):
            return value
        if isinstance(value, dict):
            for key in ("answers", "results", "items", "routes"):
                if isinstance(value.get(key), list):
                    return value[key]
            return [value]
    idx = text.find("[")
    if idx >= 0:
        try:
            value, _ = json.JSONDecoder().raw_decode(text[idx:])
            if isinstance(value, list):
                return value
        except Exception:
            pass
    raise ValueError("no valid JSON array in reply (truncated or malformed?)")


def grade(reply_text: str, exam: dict, truncated: bool = False) -> dict:
    """Score an execution-model reply against the held-out exam. Labels stay inside this function."""
    items = exam["items"]
    total = len(items)
    answers: dict[str, str] = {}
    parse_error = None

    def norm(value) -> str:
        return re.sub(r"[^a-z0-9]+", "-", str(value or "").strip().lower()).strip("-")

    try:
        parsed = parse_answer_array(reply_text)
        for row in parsed:
            if not isinstance(row, dict):
                continue
            mid = str(row.get("id") or row.get("message_id") or "").strip()
            job = norm(row.get("job") or row.get("job_id") or row.get("route") or "")
            if mid and job:
                answers[mid] = job
    except ValueError as exc:
        parse_error = str(exc)

    correct = 0
    failures = []
    for it in items:
        got = answers.get(it["id"])
        if got == norm(it["job"]):
            correct += 1
        else:
            if parse_error:
                kind = "truncated_reply" if truncated else "unparseable_reply"
            else:
                kind = "missing_answer" if not got else "wrong_job"
            failures.append({"message": it["message"], "model_answered": got,
                             "failure": kind, "_item_id": it["id"]})
    return {
        "score": 0.0 if parse_error else (round(correct / total, 4) if total else 0.0),
        "correct": 0 if parse_error else correct,
        "total": total,
        "failures": failures,
        "parse_error": parse_error,
        "truncated": bool(parse_error and truncated),
    }


FAILURE_KEYS = ("message", "model_answered", "failure")


def sanitize_failures(failures: list[dict]) -> list[dict]:
    """Data-isolation guardrail: whitelist only the keys the editor is allowed to see.

    Drops expected labels, item ids and anything else that could leak the held-out set Q.
    """
    out = []
    for f in failures or []:
        row = {}
        for k in FAILURE_KEYS:
            v = f.get(k)
            if isinstance(v, str):
                v = v[:300]
            row[k] = v
        out.append(row)
    return out


# --------------------------------------------------------------------------- harness edits

def apply_edit(harness: str, edit: dict, max_chars: int) -> tuple[str | None, str | None]:
    """Apply one candidate edit to a harness copy. Returns (new_harness, error)."""
    if not isinstance(edit, dict):
        return None, "edit is not an object"
    op = str(edit.get("op") or "append").strip().lower()
    text = str(edit.get("text") or "").strip()
    if not text:
        return None, "empty edit text"
    if op == "append":
        new = harness.rstrip() + "\n\n" + text + "\n"
    elif op == "prepend":
        new = text + "\n\n" + harness.lstrip()
    elif op == "replace":
        find = str(edit.get("find") or "")
        if not find:
            return None, "replace edit without find"
        if find not in harness:
            return None, "replace: find text not present in harness"
        new = harness.replace(find, text, 1)
    else:
        return None, f"unknown op {op!r}"
    if len(new) > max_chars:
        return None, f"candidate exceeds max_harness_chars ({max_chars})"
    if new.strip() == harness.strip():
        return None, "no-op edit"
    return new, None


def pick_promotion(baseline_score: float, candidates: list[dict]) -> int | None:
    """Strict hill-climb: index of the best candidate if it beats baseline, else None."""
    best_i, best_s = None, baseline_score
    for idx, cand in enumerate(candidates):
        score = cand.get("score")
        if score is None or not isinstance(score, (int, float)):
            continue
        if score > best_s:
            best_i, best_s = idx, score
    return best_i


# --------------------------------------------------------------------------- model calls

EDITOR_RULES = """You are a harness editor for an LLM router. You receive the current harness text and a log of failures from running it. You never see the correct answers or the scoring set — improve the harness only from the failure patterns.

Write exactly {k} distinct candidate edits. Return a JSON array of {k} objects and nothing else. Each object:
  {{"op": "append" | "prepend" | "replace", "find": "<exact text that exists in the harness; replace only>", "text": "<new text>", "rationale": "<max 8 words>"}}
Rules:
- Each edit adds or changes at most 40 words of plain text.
- Plain text only: no markdown headings (##), no emoji, no bold/bullets with special characters; match the existing list style (`- job-id: description`).
- Only routing rules, keyword hints, disambiguation or wording — no tools, no code, no placeholders.
- Never change the required answer format; the router must still answer with one job id per message.
- Make the {k} edits distinct from each other.
- A failure means the router picked the wrong job for a message; add the keyword/rule that would have prevented it.
"""


def editor_messages(harness: str, failures: list[dict], k: int) -> tuple[str, str]:
    """Build the editor prompt. Never receives the exam or expected labels."""
    system = EDITOR_RULES.format(k=k)
    user = json.dumps({"harness": harness, "failure_log": sanitize_failures(failures)},
                      ensure_ascii=False, indent=1)
    return system, user


def propose_edits(cfg: dict, auth: tuple[str, str], harness: str, failures: list[dict],
                  k: int, totals: dict) -> list[dict]:
    system, user = editor_messages(harness, failures, k)
    content, usage, finish_reason = chat(cfg, auth, cfg["editor_model"], system, user,
                                         int(cfg.get("max_tokens_editor", 2500)))
    add_usage(totals, usage)
    try:
        parsed = parse_json_blob(content)
    except ValueError:
        return []
    if isinstance(parsed, dict):
        for key in ("edits", "candidates", "candidate_edits"):
            if isinstance(parsed.get(key), list):
                parsed = parsed[key]
                break
        else:
            parsed = [parsed]
    if not isinstance(parsed, list):
        return []
    return [e for e in parsed if isinstance(e, dict)][: max(k * 2, k)]


def run_execution(cfg: dict, auth: tuple[str, str], harness: str, exam: dict,
                  totals: dict) -> dict:
    """Run the frozen execution model with `harness` on the whole held-out exam in one call."""
    msgs = [{"id": it["id"], "message": it["message"]} for it in exam["items"]]
    valid_ids = sorted({it["job"] for it in exam["items"]})
    user = ("Route each message to exactly one Hermes job id.\nValid job ids: "
            + ", ".join(valid_ids)
            + "\n\nMessages (JSON):\n"
            + json.dumps(msgs, ensure_ascii=False, indent=1)
            + '\n\nAnswer with a single JSON array ONLY — no markdown, no commentary, no extra keys: '
              '[{"id": "<message id>", "job": "<job id>"}]. Always use this JSON format.')
    content, usage, finish_reason = chat(cfg, auth, cfg["execution_model"], harness, user,
                                         int(cfg.get("max_tokens_exec", 4000)))
    add_usage(totals, usage)
    result = grade(content, exam, truncated=(finish_reason == "length"))
    result["finish_reason"] = finish_reason
    result["reply_excerpt"] = content[:400]
    return result


# --------------------------------------------------------------------------- loop

def load_exam(cfg: dict) -> tuple[dict, str]:
    path = resolve(cfg["exam"])
    exam = load_json(path)
    items = exam.get("items") or []
    min_items = int(cfg.get("min_exam_items", 8))
    if len(items) < min_items:
        raise LoopError(f"exam has {len(items)} items, need at least {min_items}")
    ids = [it.get("id") for it in items]
    if len(set(ids)) != len(ids):
        raise LoopError("exam item ids are not unique")
    known = {j["id"] for j in load_json(ROOT / "jobs.json")["jobs"]}
    unknown = sorted({it.get("job") for it in items} - known)
    if unknown:
        raise LoopError(f"exam jobs not in jobs.json: {unknown}")
    return exam, sha256_text(path.read_text(encoding="utf-8"))


def run_loop(cfg: dict, args, log=print) -> dict:
    rounds_n = args.rounds if args.rounds is not None else int(cfg.get("rounds", 3))
    k = args.k if args.k is not None else int(cfg.get("k", 8))
    if args.execution_model:
        cfg["execution_model"] = args.execution_model
    if args.editor_model:
        cfg["editor_model"] = args.editor_model
    max_chars = int(cfg.get("max_harness_chars", 6000))
    max_cost = float(cfg.get("max_cost_usd", 1.0))
    patience = int(cfg.get("convergence_patience", 2))

    auth = load_auth(cfg)
    exam, exam_sha = load_exam(cfg)
    harness_path = resolve(cfg["harness"])
    harness0 = harness_path.read_text(encoding="utf-8")
    totals: dict = {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0.0}
    started = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    log(f"harness loop: exam {len(exam['items'])} items | rounds={rounds_n} k={k} | "
        f"exec={cfg['execution_model']} editor={cfg['editor_model']}")

    current = harness0
    baseline = run_execution(cfg, auth, current, exam, totals)
    initial = {"score": baseline["score"], "correct": baseline["correct"],
               "total": baseline["total"], "failures": sanitize_failures(baseline["failures"])}
    log(f"v0 baseline: {baseline['correct']}/{baseline['total']} = {baseline['score']:.3f} "
        f"({len(baseline['failures'])} failures)")
    rounds_out: list[dict] = []
    stale = 0
    stop_reason = "max_rounds"
    prev_score = baseline["score"]

    for r in range(1, rounds_n + 1):
        if not baseline["failures"]:
            stop_reason = "perfect_score"
            break
        edits = propose_edits(cfg, auth, current, baseline["failures"], k, totals)
        log(f"round {r}: editor proposed {len(edits)} edits")
        cands: list[dict] = []
        cand_harness: dict[int, str] = {}
        for i, e in enumerate(edits, 1):
            new_h, err = apply_edit(current, e, max_chars)
            row = {"index": i, "op": str(e.get("op") or "append"), "rationale": str(e.get("rationale") or "")[:160],
                   "text": str(e.get("text") or "")[:400]}
            if err:
                row.update(status="invalid", error=err, score=None)
            else:
                res = run_execution(cfg, auth, new_h, exam, totals)
                cand_harness[i] = new_h
                row.update(status="scored", score=res["score"], correct=res["correct"], total=res["total"],
                           failures=res["failures"])
            cands.append(row)
            log(f"  cand {i:>2} [{row['status']}] score={row.get('score')} "
                f"{('err=' + str(row.get('error'))) if row.get('error') else row['rationale'][:70]}")

        best_idx = pick_promotion(baseline["score"], cands)
        promoted = False
        promoted_edit = None
        if best_idx is not None:
            win = cands[best_idx]
            winner_text = cand_harness.get(win["index"], current)
            win_failures = win.pop("failures", [])
            baseline = {"score": win["score"], "correct": win["correct"], "total": win["total"],
                        "failures": win_failures, "parse_error": None}
            current = winner_text
            promoted = True
            stale = 0
            best_edit = edits[best_idx] if best_idx < len(edits) else {}
            promoted_edit = {"round": r, "candidate": win["index"], "score": win["score"],
                             "op": best_edit.get("op"), "find": best_edit.get("find"),
                             "text": best_edit.get("text"), "rationale": best_edit.get("rationale")}
        else:
            stale += 1
        for c in cands:
            c.pop("failures", None)
        rounds_out.append({
            "round": r, "baseline_before": prev_score,
            "score_after": baseline["score"], "correct_after": baseline["correct"],
            "candidates": cands, "promoted": promoted, "promoted_candidate": promoted_edit,
        })
        prev_score = baseline["score"]
        log(f"round {r}: promoted={promoted} score_after={baseline['score']:.3f} "
            f"cost=${totals['cost_usd']:.4f}")
        if baseline["score"] >= 1.0:
            stop_reason = "perfect_score"
            break
        if stale >= patience:
            stop_reason = "no_improvement"
            break
        if totals["cost_usd"] > max_cost:
            stop_reason = "budget_exceeded"
            break

    final_harness = current
    improved = final_harness.strip() != harness0.strip()
    if improved and not args.no_apply:
        harness_path.write_text(final_harness, encoding="utf-8")

    return {
        "started_at": started,
        "finished_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "config": {k2: cfg.get(k2) for k2 in ("execution_model", "editor_model", "rounds", "k",
                                              "temperature", "max_harness_chars", "max_cost_usd")},
        "rounds_requested": rounds_n, "k_requested": k,
        "exam": {"path": cfg["exam"], "items": len(exam["items"]), "sha256": exam_sha},
        "harness_path": cfg["harness"], "harness_sha256_before": sha256_text(harness0),
        "harness_sha256_after": sha256_text(final_harness), "harness_changed": improved,
        "harness_applied": bool(improved and not args.no_apply),
        "stop_reason": stop_reason, "usage": totals,
        "initial": initial,
        "rounds": rounds_out,
        "final": {"score": baseline["score"], "correct": baseline["correct"], "total": baseline["total"],
                  "failures": sanitize_failures(baseline["failures"])},
        "harness_final": final_harness,
    }


def write_report(snap: dict, outdir: Path, log=print) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "snapshot.json").write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (outdir / "harness-final.md").write_text(snap["harness_final"], encoding="utf-8")
    rounds = snap["rounds"]
    init = snap.get("initial", {}).get("score")
    lines = []
    lines.append(f"# Harness loop report — {outdir.name}\n")
    lines.append(f"- Harness: `{snap['harness_path']}` · sha256 `{snap['harness_sha256_before'][:12]}` → "
                 f"`{snap['harness_sha256_after'][:12]}`" + (" (changed)" if snap["harness_changed"] else " (unchanged)"))
    lines.append(f"- Exam: `{snap['exam']['path']}` · {snap['exam']['items']} items · sha256 `{snap['exam']['sha256'][:12]}` (held out from the editor)")
    lines.append(f"- Execution model (frozen): `{snap['config']['execution_model']}` · Editor model: `{snap['config']['editor_model']}` · temperature {snap['config']['temperature']}")
    lines.append(f"- Rounds requested: {snap['rounds_requested']} · k: {snap['k_requested']} · stop reason: `{snap['stop_reason']}`")
    lines.append(f"- Cost: ${snap['usage']['cost_usd']:.4f} · {snap['usage']['calls']} calls · "
                 f"{snap['usage']['prompt_tokens']} prompt → {snap['usage']['completion_tokens']} completion tokens")
    lines.append("")
    lines.append("## Result\n")
    init = snap.get("initial", {})
    lines.append(f"- Baseline v0: **{init.get('score', 0):.3f}** ({init.get('correct')}/{init.get('total')})")
    rows = []
    for rd in rounds:
        valid = [c for c in rd["candidates"] if c.get("score") is not None]
        best = max(valid, key=lambda c: c["score"]) if valid else None
        rows.append((rd["round"], f"{len(valid)}/{len(rd['candidates'])}",
                     (f"{best['score']:.3f}" if best else "—"),
                     f"{rd['score_after']:.3f} ({rd['correct_after']}/{snap['final']['total']})",
                     "yes" if rd["promoted"] else "no"))
    lines.append("")
    lines.append("| Round | Valid candidates | Best candidate score | Score after round | Promoted |")
    lines.append("|---|---|---|---|---|")
    for row in rows:
        lines.append("| " + " | ".join(str(x) for x in row) + " |")
    lines.append("")
    final = snap["final"]
    lines.append(f"- **Final score: {final['score']:.3f}** ({final['correct']}/{final['total']})")
    lines.append(f"- Harness file {'was updated in place with the promoted version' if snap.get('harness_applied') else 'was not modified'}"
                 + ("; rejected candidates were discarded." if rounds else "."))
    lines.append("")
    lines.append("## Promoted edits\n")
    promoted = [rd["promoted_candidate"] for rd in rounds if rd.get("promoted_candidate")]
    if not promoted:
        lines.append("- None — no candidate beat the baseline; the hand-written harness stays.")
    for p in promoted:
        txt = (p.get("text") or "").strip().replace("\n", " ")[:300]
        lines.append(f"- Round {p['round']} candidate {p['candidate']} (score {p['score']:.3f}): "
                     f"`{p['op']}` — {txt}" + (f" · rationale: {p['rationale']}" if p.get("rationale") else ""))
    lines.append("")
    lines.append("## Final failures (sanitised — same view the editor gets)\n")
    if not final["failures"]:
        lines.append("- None — exam fully passed.")
    for f in final["failures"]:
        lines.append(f"- `{f['message']}` → answered `{f['model_answered']}` ({f['failure']})")
    lines.append("")
    lines.append("## Guardrails\n")
    lines.append("- Editor payload keys: `harness` + `failure_log` only; failure rows whitelist "
                 "`message`, `model_answered`, `failure` — expected labels never leave the scoring path.")
    lines.append("- Promotion is strict hill-climbing: a candidate replaces the baseline only on a strictly higher exam score.")
    lines.append("- Exam file is read once at start (sha256 recorded); the loop never writes it.")
    lines.append("- Re-run: `python3 jobs/harness-loop/loop.py --config jobs/harness-loop/config.json --out jobs/harness-loop/reports`")
    lines.append("")
    report = outdir / "report.md"
    report.write_text("\n".join(lines), encoding="utf-8")
    log(f"wrote {report}")
    return report


# --------------------------------------------------------------------------- self-check

def self_check() -> int:
    """Offline assertions for parsing, edit application, grading and the isolation guard."""
    ok = 0

    def check(cond, msg):
        nonlocal ok
        if not cond:
            raise AssertionError(msg)
        ok += 1

    # JSON extraction
    check(parse_json_blob('```json\n[{"id":"a","job":"b"}]\n```') == [{"id": "a", "job": "b"}], "fenced array")
    check(parse_json_blob('Here you go: [{"id":"a","job":"b"}] done') == [{"id": "a", "job": "b"}], "prose array")
    try:
        parse_json_blob("no json here")
        raise AssertionError("invalid json should raise")
    except ValueError:
        ok += 1

    harness = "# H\n- a (A) — one\n- b (B) — two\n"
    # apply_edit
    new, err = apply_edit(harness, {"op": "append", "text": "rule: x"}, 500)
    check(err is None and new.rstrip().endswith("rule: x"), "append")
    new, err = apply_edit(harness, {"op": "prepend", "text": "rule: top"}, 500)
    check(err is None and new.lstrip().startswith("rule: top"), "prepend")
    new, err = apply_edit(harness, {"op": "replace", "find": "- b (B) — two", "text": "- b (B) — two or three"}, 500)
    check(err is None and "two or three" in new, "replace")
    _, err = apply_edit(harness, {"op": "replace", "find": "nope", "text": "x"}, 500)
    check(err is not None, "replace missing find rejected")
    _, err = apply_edit(harness, {"op": "append", "text": "x" * 600}, 500)
    check(err is not None, "size cap rejected")
    _, err = apply_edit(harness, {"op": "append", "text": "  "}, 500)
    check(err is not None, "empty text rejected")
    _, err = apply_edit(harness, {"op": "bogus", "text": "x"}, 500)
    check(err is not None, "unknown op rejected")

    # grading
    exam = {"items": [{"id": "q1", "message": "m1", "job": "alpha"},
                      {"id": "q2", "message": "m2", "job": "beta"},
                      {"id": "q3", "message": "m3", "job": "alpha"}]}
    res = grade('[{"id":"q1","job":"alpha"},{"id":"q2","job":"beta"},{"id":"q3","job":"alpha"}]', exam)
    check(res["score"] == 1.0 and res["failures"] == [], "perfect grade")
    res = grade('[{"id":"q1","job":"beta"},{"id":"q2","job":"beta"}]', exam)
    check(res["correct"] == 1 and len(res["failures"]) == 2, "partial grade")
    check(res["failures"][0]["failure"] == "wrong_job", "wrong_job failure")
    check(res["failures"][1]["failure"] == "missing_answer", "missing_answer failure")
    res = grade("sorry, no idea", exam)
    check(res["score"] == 0.0 and res["failures"][0]["failure"] == "unparseable_reply", "unparseable grade")
    res = grade('[{"id":"q1","job":"alpha"},{"id":"q2"', exam, truncated=True)
    check(res["score"] == 0.0 and res["failures"][0]["failure"] == "truncated_reply",
          "truncated reply scores 0 (no partial credit)")

    # isolation guard: labels must never survive sanitisation / reach the editor payload
    raw = [{"message": "m1", "model_answered": "beta", "failure": "wrong_job",
            "expected": "alpha", "_item_id": "q1", "job": "alpha"}]
    clean = sanitize_failures(raw)
    check(set(clean[0]) == set(FAILURE_KEYS), "failure keys whitelisted")
    system, user = editor_messages(harness, raw, 8)
    check('"expected"' not in user and "_item_id" not in user, "labels stripped from editor payload")
    check('"alpha"' not in user.split("failure_log")[1], "expected value not in failure_log")

    # promotion rule
    cands = [{"score": 0.5}, {"score": 0.75}, {"score": 0.75}, {"score": None}]
    check(pick_promotion(0.5, cands) == 1, "promote best strictly above baseline (first max)")
    check(pick_promotion(0.75, cands) is None, "tie does not promote")
    check(pick_promotion(0.9, cands) is None, "no promotion when nobody beats baseline")

    print(f"self-check: OK ({ok} checks passed)")
    return 0


# --------------------------------------------------------------------------- cli

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Loop-written harness optimiser (see jobs/harness-loop/REQUEST.md)")
    ap.add_argument("--config", default="jobs/harness-loop/config.json")
    ap.add_argument("--out", default="jobs/harness-loop/reports")
    ap.add_argument("--date", default=None)
    ap.add_argument("--rounds", type=int, default=None)
    ap.add_argument("--k", type=int, default=None)
    ap.add_argument("--execution-model", default=None)
    ap.add_argument("--editor-model", default=None)
    ap.add_argument("--no-apply", action="store_true", help="do not write the promoted harness back")
    ap.add_argument("--self-check", action="store_true")
    args = ap.parse_args(argv)
    if args.self_check:
        return self_check()
    cfg = load_json(resolve(args.config))
    try:
        snap = run_loop(cfg, args)
    except LoopError as exc:
        print(f"harness-loop failed: {exc}", file=sys.stderr)
        return 2
    date = args.date or dt.datetime.now(dt.timezone.utc).date().isoformat()
    outdir = resolve(args.out) / date
    write_report(snap, outdir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
