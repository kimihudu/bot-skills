#!/usr/bin/env python3
"""Validate the traceability, UAEP and CTO7 blocks in an issue or MR/PR description.

Usage:
    python3 scripts/trace_check.py --roadmap docs/roadmap.md --file description.md

Exit codes:
    0   valid
    2   setup error (bad arguments, roadmap missing/unreadable, unreadable description)
    21  traceability missing (Roadmap-Stage or Spec missing, empty or placeholder; placeholder Spec-Hash)
    22  stage or spec wrong (unknown Roadmap-Stage; Spec without anchor; missing spec file or heading)
    23  spec drift (recorded Spec-Hash differs from the current spec section)
    24  UAEP incomplete (block missing; any of UAEP-01..UAEP-08 missing or placeholder)
    25  CTO7 invalid (block/layer missing; bad format; placeholder proof/reason; L3, L5 or L6 N/A)
    26  milestone gate failed (PENDING/FAIL layer; missing or incomplete uaep-summary; L7 PASS with an L1-L6 FAIL)

Standard library only (Python 3.11+). Read-only: it never edits files.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import tomllib
from pathlib import Path

EXIT_SETUP = 2
EXIT_TRACE_MISSING = 21
EXIT_STAGE_SPEC = 22
EXIT_DRIFT = 23
EXIT_UAEP = 24
EXIT_CTO7 = 25
EXIT_MILESTONE = 26

UAEP_STEPS = range(1, 9)
CTO7_LAYERS = range(1, 8)
NEVER_NA = (3, 5, 6)


class ValidationError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def slug(heading: str) -> str:
    """Heading slug shared by GitLab and GitHub for simple lowercase headings."""
    text = heading.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"\s+", "-", text).strip("-")


def is_placeholder(value: str | None) -> bool:
    """Empty, missing or angle-bracket placeholder (e.g. <objective, constraints>)."""
    if value is None:
        return True
    v = value.strip()
    if not v:
        return True
    if re.search(r"<[^>]+>", v):
        return True
    return v.lower() in {"tbd", "todo", "..."}


def extract_block(text: str, name: str) -> str | None:
    m = re.search(
        r"<!--\s*block:" + re.escape(name) + r"\s*-->(.*?)<!--\s*/block:" + re.escape(name) + r"\s*-->",
        text,
        re.S | re.I,
    )
    return m.group(1) if m else None


def parse_kv(inner: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in inner.splitlines():
        line = line.strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        out[key.strip()] = value.strip()
    return out


def load_roadmap(path: str) -> dict:
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        raise ValidationError(EXIT_SETUP, f"roadmap unreadable: {path}: {exc}") from exc
    m = re.search(
        r"<!--\s*roadmap-stages:start\s*-->(.*?)<!--\s*roadmap-stages:end\s*-->", raw, re.S | re.I
    )
    if not m:
        raise ValidationError(EXIT_SETUP, f"roadmap-stages block not found in {path}")
    fm = re.search(r"```toml\s*\n(.*?)```", m.group(1), re.S)
    if not fm:
        raise ValidationError(EXIT_SETUP, f"no ```toml block inside roadmap-stages in {path}")
    try:
        data = tomllib.loads(fm.group(1))
    except tomllib.TOMLDecodeError as exc:
        raise ValidationError(EXIT_SETUP, f"roadmap TOML invalid: {exc}") from exc
    stages = {s["id"]: s for s in data.get("stages", []) if isinstance(s, dict) and "id" in s}
    if not stages:
        raise ValidationError(EXIT_SETUP, f"roadmap has no [[stages]] in {path}")
    return stages


def spec_section(spec_file: Path, heading_slug: str) -> str:
    """Return the section text: heading line to the next heading of the same or higher level."""
    text = spec_file.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    start = level = None
    for i, line in enumerate(lines):
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if m and slug(m.group(2)) == heading_slug:
            start, level = i, len(m.group(1))
            break
    if start is None:
        raise ValidationError(
            EXIT_STAGE_SPEC, f"heading '#{heading_slug}' not found in {spec_file.as_posix()}"
        )
    end = len(lines)
    for j in range(start + 1, len(lines)):
        m = re.match(r"^(#{1,6})\s+", lines[j])
        if m and len(m.group(1)) <= level:
            end = j
            break
    section = "\n".join(lines[start:end]).rstrip("\n")
    return section + "\n"


def validate(text: str, roadmap_path: str, root: str) -> None:
    stages = load_roadmap(roadmap_path)
    milestone_close = bool(re.search(r"(?im)^\s*Milestone-Close\s*:", text))

    # ---- traceability
    tb = extract_block(text, "traceability")
    if tb is None:
        raise ValidationError(EXIT_TRACE_MISSING, "missing <!-- block:traceability -->")
    t = parse_kv(tb)
    stage = t.get("Roadmap-Stage")
    spec = t.get("Spec")
    spec_hash = t.get("Spec-Hash")
    if is_placeholder(stage):
        raise ValidationError(EXIT_TRACE_MISSING, "Roadmap-Stage missing, empty or placeholder")
    if is_placeholder(spec):
        raise ValidationError(EXIT_TRACE_MISSING, "Spec missing, empty or placeholder")
    if stage not in stages:
        raise ValidationError(EXIT_STAGE_SPEC, f"unknown Roadmap-Stage {stage!r}")
    if "#" not in spec:
        raise ValidationError(EXIT_STAGE_SPEC, f"Spec has no anchor: {spec!r}")
    spec_path, _, heading = spec.partition("#")
    spec_path, heading = spec_path.strip(), heading.strip()
    if not heading:
        raise ValidationError(EXIT_STAGE_SPEC, f"Spec anchor is empty: {spec!r}")
    full = Path(root) / spec_path
    if not full.exists():
        raise ValidationError(EXIT_STAGE_SPEC, f"spec file not found: {spec_path}")
    section = spec_section(full, slug(heading))

    if spec_hash is not None:
        if is_placeholder(spec_hash):
            raise ValidationError(EXIT_TRACE_MISSING, "Spec-Hash is a placeholder")
        m = re.fullmatch(r"sha256:([0-9a-fA-F]{64})", spec_hash.strip())
        if not m:
            raise ValidationError(EXIT_TRACE_MISSING, "Spec-Hash is not sha256:<64 hex>")
        actual = hashlib.sha256(section.encode("utf-8")).hexdigest()
        if m.group(1).lower() != actual:
            raise ValidationError(
                EXIT_DRIFT,
                f"spec drift: recorded {m.group(1)[:12]}… != current {actual[:12]}… ({spec})",
            )

    # ---- uaep
    ub = extract_block(text, "uaep")
    if ub is None:
        raise ValidationError(EXIT_UAEP, "missing <!-- block:uaep -->")
    u = parse_kv(ub)
    for n in UAEP_STEPS:
        key = next((k for k in u if k.upper().startswith(f"UAEP-0{n}")), None)
        if key is None or is_placeholder(u[key]):
            raise ValidationError(EXIT_UAEP, f"UAEP-0{n} missing or placeholder")

    # ---- cto7
    cb = extract_block(text, "cto7")
    if cb is None:
        raise ValidationError(EXIT_CTO7, "missing <!-- block:cto7 -->")
    c = parse_kv(cb)
    results: dict[int, str] = {}
    for n in CTO7_LAYERS:
        key = next((k for k in c if k.upper().startswith(f"L{n}-") or k.upper() == f"L{n}"), None)
        if key is None:
            raise ValidationError(EXIT_CTO7, f"L{n} layer missing")
        val = c[key].strip()
        if val.upper().startswith("N/A"):
            reason = val.split(":", 1)[1].strip() if ":" in val else ""
            if n in NEVER_NA:
                raise ValidationError(EXIT_CTO7, f"L{n} may never be N/A")
            if is_placeholder(reason):
                raise ValidationError(EXIT_CTO7, f"L{n} N/A needs a real reason")
            results[n] = "N/A"
            continue
        m = re.match(
            r"^(required|optional)\s*\|\s*proof:\s*(.*?)\s*\|\s*result:\s*([A-Za-z]+)\s*$",
            val,
            re.S,
        )
        if not m:
            raise ValidationError(EXIT_CTO7, f"L{n} invalid format: {val[:70]!r}")
        proof, result = m.group(2), m.group(3).upper()
        if is_placeholder(proof):
            raise ValidationError(EXIT_CTO7, f"L{n} proof is a placeholder")
        if result not in {"PENDING", "PASS", "WARN", "FAIL"}:
            raise ValidationError(EXIT_CTO7, f"L{n} invalid result {result!r}")
        results[n] = result

    # ---- milestone gate
    if milestone_close:
        if results.get(7) == "PASS" and any(results.get(n) == "FAIL" for n in range(1, 7)):
            raise ValidationError(EXIT_MILESTONE, "L7 PASS while L1-L6 contains a FAIL")
        pending = [f"L{n}={results.get(n)}" for n in CTO7_LAYERS
                   if results.get(n) in {"PENDING", "FAIL"}]
        if pending:
            raise ValidationError(
                EXIT_MILESTONE, "milestone close blocked by: " + ", ".join(pending)
            )
        sb = extract_block(text, "uaep-summary")
        if sb is None:
            raise ValidationError(EXIT_MILESTONE, "milestone close missing <!-- block:uaep-summary -->")
        s = parse_kv(sb)
        for key in ("CEDP-Run-ID", "UAEP-Summary", "Learn-Stored", "Handoff-Doc"):
            if is_placeholder(s.get(key)):
                raise ValidationError(EXIT_MILESTONE, f"uaep-summary {key} missing or placeholder")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate traceability / UAEP / CTO7 blocks")
    ap.add_argument("--roadmap", required=True, help="path to docs/roadmap.md")
    ap.add_argument("--file", required=True, help="issue / MR / PR description file")
    ap.add_argument("--root", default=".", help="repo root used to resolve spec files (default: .)")
    args = ap.parse_args(argv)  # argparse exits 2 on bad arguments

    try:
        text = Path(args.file).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"ERROR {EXIT_SETUP}: cannot read description file: {exc}", file=sys.stderr)
        return EXIT_SETUP
    try:
        validate(text, args.roadmap, args.root)
    except ValidationError as exc:
        print(f"ERROR {exc.code}: {exc.message}", file=sys.stderr)
        return exc.code
    print("trace_check: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
