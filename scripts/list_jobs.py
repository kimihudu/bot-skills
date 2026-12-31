#!/usr/bin/env python3
"""Print the bot-skills job index table for chat/CLI use."""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def cadence(v):
    if v is None:
        return "—"
    if v >= 1:
        return "daily"
    if v >= 0.1:
        return "weekly"
    return "monthly"


def report_name(path):
    if not path:
        return "—"
    return pathlib.PurePosixPath(path).name


def main():
    cfg = json.loads((ROOT / "jobs.json").read_text())
    jobs = cfg.get("jobs", [])

    runs = []
    for line in (ROOT / "runs.jsonl").read_text().splitlines():
        if line.strip():
            try:
                runs.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    last = {}
    for run in runs:
        last[run.get("task")] = run

    routine = {}
    rpath = ROOT / "routines.csv"
    if rpath.exists():
        for i, line in enumerate(rpath.read_text().splitlines()):
            parts = line.split(",")
            if i == 0 or len(parts) < 2:
                continue
            try:
                routine[parts[0].strip()] = float(parts[1])
            except ValueError:
                pass

    rows = []
    for job in jobs:
        run = last.get(job["id"], {})
        when = (run.get("time") or "").replace("T", " ")[:16] or "—"
        result = run.get("result") or "—"
        cad = cadence(routine.get(job["id"]))
        callout = job.get("callout") or job.get("name") or ""
        rows.append((callout, job["id"], cad, when, result, report_name(job.get("report"))))

    widths = [max(len(str(r[i])) for r in [("Callout", "Job ID", "Routine", "Last run (UTC)", "Result", "Report"), *rows]) for i in range(6)]
    fmt = "  ".join(f"{{:<{w}}}" for w in widths)
    header = fmt.format("Callout", "Job ID", "Routine", "Last run (UTC)", "Result", "Report")
    sep = fmt.format(*("-" * w for w in widths))
    daily = sum(1 for j in jobs if routine.get(j["id"], 0) >= 1)
    updated = cfg.get("updated") or "—"
    print(f"Happy Hands job index — {len(jobs)} jobs · {daily} daily · updated {updated}")
    print("```")
    print(header)
    print(sep)
    for row in rows:
        print(fmt.format(*row))
    print("```")
    print("Call a job by its Callout · full board: https://kimihudu.github.io/bot-skills/")


if __name__ == "__main__":
    main()
