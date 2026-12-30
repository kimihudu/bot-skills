#!/usr/bin/env python3
"""Build the GitHub Pages job board (root index.html) from jobs.json + runs.jsonl.

Run after a job run or a jobs.json change:  python3 scripts/build_index.py
"""
from __future__ import annotations

import html
import json
import pathlib
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = "https://github.com/kimihudu/bot-skills/blob/main/"


def esc(s):
    return html.escape(str(s or ""))


def cadence(v):
    if v is None:
        return ("—", "")
    if v >= 1:
        return ("daily", "daily")
    if v >= 0.1:
        return ("weekly", "weekly")
    return ("monthly", "monthly")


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
    for r in runs:
        last[r.get("task")] = r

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
    for j in jobs:
        r = last.get(j["id"])
        when = (r or {}).get("time", "").replace("T", " ")[:16]
        result = (r or {}).get("result", "—")
        report = j.get("report") or ""
        rep_cell = (f'<a href="{REPO}{esc(report)}" target="_blank">open ↗</a>' if report
                    else f'<span class="muted">{esc(j.get("what", "no report yet"))}</span>')
        cad, cad_cls = cadence(routine.get(j["id"]))
        rows.append(
            "<tr>"
            f'<td class="call">{esc(j.get("callout") or j["name"])}</td>'
            f'<td>{esc(j["name"])}<div class="muted">{esc(j.get("what", ""))}</div></td>'
            f'<td><span class="cad {cad_cls}">{esc(cad)}</span></td>'
            f'<td class="mono">{esc(when) or "—"}</td>'
            f'<td><span class="badge {esc(result)}">{esc(result)}</span></td>'
            f"<td>{rep_cell}</td>"
            "</tr>"
        )

    daily = sum(1 for j in jobs if routine.get(j["id"], 0) >= 1)
    updated = cfg.get("updated") or datetime.now(timezone.utc).date().isoformat()
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Happy Hands bot team — job board</title>
<style>
  :root {{ color-scheme: dark; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 28px 20px 48px; background: #0b0f14; color: #e2e8f0;
          font: 14px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
  .wrap {{ max-width: 1080px; margin: 0 auto; }}
  h1 {{ margin: 0 0 4px; font-size: 22px; letter-spacing: -.01em; }}
  .sub {{ color: #8b98a5; font-size: 13px; margin-bottom: 18px; }}
  .links {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 22px; }}
  .links a {{ color: #60a5fa; text-decoration: none; border: 1px solid #1e293b; background: #111720;
              padding: 7px 12px; border-radius: 10px; font-size: 13px; }}
  .links a:hover {{ border-color: #334155; }}
  .box {{ background: #111720; border: 1px solid #1e293b; border-radius: 14px; overflow: hidden; }}
  table {{ width: 100%; border-collapse: collapse; }}
  th, td {{ text-align: left; padding: 11px 14px; border-bottom: 1px solid #1e293b; vertical-align: top; }}
  th {{ font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: #94a3b8; }}
  tr:last-child td {{ border-bottom: 0; }}
  .call {{ color: #93c5fd; font-weight: 600; white-space: nowrap; }}
  .muted {{ color: #8b98a5; font-size: 12px; }}
  .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; color: #cbd5e1; white-space: nowrap; }}
  .badge {{ font-size: 11px; padding: 2px 8px; border-radius: 999px; background: #1e293b; color: #cbd5e1; }}
  .badge.done {{ background: #14532d; color: #86efac; }}
  .badge.failed {{ background: #7f1d1d; color: #fca5a5; }}
  .badge.needs_approval {{ background: #78350f; color: #fcd34d; }}
  .cad {{ font-size: 11px; color: #94a3b8; }}
  .cad.daily {{ color: #86efac; }}
  a {{ color: #60a5fa; }}
  footer {{ margin-top: 16px; color: #64748b; font-size: 12px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Happy Hands bot team — job board</h1>
  <div class="sub">{len(jobs)} jobs · {daily} daily · latest reports &amp; last run · updated {esc(updated)}</div>
  <div class="links">
    <a href="./graph/index.html">live graph (animated) ↗</a>
    <a href="./JOBS.md">job menu (JOBS.md) ↗</a>
    <a href="./runs.jsonl">run log ↗</a>
    <a href="./corrections.md">corrections ↗</a>
    <a href="https://github.com/kimihudu/bot-skills" target="_blank">repo ↗</a>
  </div>
  <div class="box">
    <table>
      <thead><tr><th>Callout</th><th>Job</th><th>Routine</th><th>Last run (UTC)</th><th>Result</th><th>Report</th></tr></thead>
      <tbody>
        {''.join(rows)}
      </tbody>
    </table>
  </div>
  <footer>Call a job by saying its callout in chat · machine-readable: <a href="./jobs.json">jobs.json</a> ·
  regenerate with <code>python3 scripts/build_index.py</code></footer>
</div>
</body>
</html>
"""
    (ROOT / "index.html").write_text(page)
    print("wrote index.html:", len(page), "bytes,", len(jobs), "jobs")


if __name__ == "__main__":
    main()
