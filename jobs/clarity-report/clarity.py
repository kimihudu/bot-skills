#!/usr/bin/env python3
"""Daily Microsoft Clarity report for Happy Hands (traffic, top pages, dead clicks, heatmap proxies).

Reads the Data Export API token from CLARITY_API_TOKEN (env or --env-file), calls
project-live-insights (1–3 days), and writes reports/<date>/report.md + snapshot.json.

Clarity limits: numOfDays 1–3, max 10 calls/day/project, 1000 rows, no heatmap images
in the API (heatmaps stay in the Clarity UI; we report scroll depth, dead clicks and rage
clicks as proxies).

Usage:
  python3 clarity.py --out reports [--days 1] [--env-file ~/.hermes/.env]
  python3 clarity.py --fixture sample.json --out /tmp/out   # offline test
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

import requests

API = "https://www.clarity.ms/export-data/api/v1/project-live-insights"


def load_env_file(path):
    if not path or not os.path.exists(path):
        return
    for line in open(path, errors="ignore"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k and os.environ.get(k) is None:
            os.environ[k] = v


def call_api(token, days, dim=None):
    params = {"numOfDays": str(days)}
    if dim:
        params["dimension1"] = dim
    r = requests.get(API, params=params,
                     headers={"Authorization": f"Bearer {token}",
                              "Content-Type": "application/json"}, timeout=40)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
    return r.json()


def metric(data, *names):
    if not isinstance(data, list):
        return []
    want = {n.lower() for n in names}
    for m in data:
        if str(m.get("metricName", "")).lower() in want:
            return m.get("information") or []
    return []


def find(row, *names):
    low = {str(k).lower(): v for k, v in (row or {}).items()}
    for n in names:
        if n.lower() in low and low[n.lower()] not in (None, ""):
            return low[n.lower()]
    return None


def num(v):
    try:
        return float(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return 0.0


def as_int(v):
    return int(num(v))


def build_report(live, by_url, days, today):
    traffic = metric(live, "Traffic")
    t0 = traffic[0] if traffic else {}
    sessions = as_int(find(t0, "totalSessionCount", "sessions"))
    bots = as_int(find(t0, "totalBotSessionCount", "botSessions"))
    users = as_int(find(t0, "distinctUserCount", "distantUserCount", "users", "totalUserCount"))
    pps = find(t0, "PagesPerSessionPercentage", "pagesPerSession")
    try:
        pps_d = round(float(pps), 2) if pps is not None else None
    except (TypeError, ValueError):
        pps_d = pps

    pages = metric(by_url, "PopularPages") or metric(live, "PopularPages")
    dead = metric(by_url, "DeadClickCount") or metric(live, "DeadClickCount")
    rage = metric(by_url, "RageClickCount") or metric(live, "RageClickCount")
    scroll = metric(by_url, "ScrollDepth") or metric(live, "ScrollDepth")

    def keyed(rows, dim_names=("Url", "URL", "url", "PageUrl", "pageUrl")):
        out = {}
        for r in rows:
            k = find(r, *dim_names) or "(unknown)"
            out[str(k)] = r
        return out

    pages_k = {str(find(r, "url", "Url", "URL")): r for r in pages if find(r, "url", "Url", "URL")}
    traffic_by_url = metric(by_url, "Traffic")
    traffic_k = keyed(traffic_by_url if traffic_by_url else traffic)
    dead_k, rage_k, scroll_k = keyed(dead), keyed(rage), keyed(scroll)
    quick_k = keyed(metric(by_url, "QuickbackClick"))
    engage_k = keyed(metric(by_url, "EngagementTime"))

    def page_rows():
        urls = set(pages_k) | set(traffic_k) | set(dead_k) | set(scroll_k)
        rows = []
        for u in urls:
            p = pages_k.get(u, {})
            t = traffic_k.get(u, {})
            d = dead_k.get(u, {})
            rg = rage_k.get(u, {})
            sc = scroll_k.get(u, {})
            qk = quick_k.get(u, {})
            en = engage_k.get(u, {})
            rows.append({
                "url": u,
                "visits": as_int(find(p, "visitsCount", "visits", "pageViews")),
                "sessions": as_int(find(t, "totalSessionCount", "sessionsCount", "sessions")),
                "dead_clicks": as_int(find(d, "subTotal", "deadClickCount", "totalDeadClickCount")),
                "dead_click_pct": find(d, "sessionsWithMetricPercentage"),
                "rage_clicks": as_int(find(rg, "subTotal", "rageClickCount")),
                "quickback": as_int(find(qk, "subTotal", "quickbackClick")),
                "scroll_depth": find(sc, "averageScrollDepth", "scrollDepth"),
                "active_seconds": find(en, "activeTime"),
            })
        rows.sort(key=lambda r: (-r["visits"], -r["dead_clicks"]))
        return rows

    rows = page_rows()
    low = [r for r in rows if 0 < r["visits"] < 5]
    sc_all = metric(live, "ScrollDepth")
    en_all = metric(live, "EngagementTime")
    sc0 = find(sc_all[0], "averageScrollDepth") if sc_all else None
    en_a = find(en_all[0], "activeTime") if en_all else None
    en_t = find(en_all[0], "totalTime") if en_all else None

    md = [f"# Clarity Report — {today}", "",
          f"Window: last {days} day(s) (Clarity API allows 1–3) · generated "
          f"{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}", ""]
    md += ["## Traffic", "",
           f"- Sessions: **{sessions:,}** · bot sessions: **{bots:,}**",
           f"- Users (distinct): **{users:,}**",
           f"- Pages per session: **{pps_d if pps_d is not None else 'n/a'}**",
           f"- Avg scroll depth: **{sc0 if sc0 is not None else '—'}%** · active time "
           f"{en_a if en_a is not None else '—'}s of {en_t if en_t is not None else '—'}s", ""]
    md += ["## Pages — visits, dead clicks, rage clicks", "",
           "| Page | Visits | Sessions | Dead clicks | Rage clicks | Quickback | Scroll depth |",
           "|---|---|---|---|---|---|---|"]
    for r in rows[:25]:
        md.append(f"| {r['url']} | {r['visits']:,} | {r['sessions']:,} | "
                  f"{r['dead_clicks']:,} | {r['rage_clicks']:,} | {r['quickback']:,} | "
                  f"{r['scroll_depth'] if r['scroll_depth'] is not None else '—'} |")
    if not rows:
        md.append("| (no page rows returned) | | | | | | |")
    md += ["", "## Low-traffic pages (under 5 visits)", ""]
    md += [f"- {r['url']} — {r['visits']} visits, {r['sessions']} sessions" for r in low] or ["- none"]
    md += ["", "## Dead clicks — what to fix", ""]
    dead_rows = [r for r in rows if r["dead_clicks"] > 0]
    md += [f"- **{r['url']}** — {r['dead_clicks']} dead clicks, {r['rage_clicks']} rage clicks"
           for r in dead_rows[:15]] or ["- none detected in this window"]
    md += ["", "## Heatmap", "",
           "- Heatmap images are not exposed by the Clarity Data Export API — open the project at "
           "https://clarity.microsoft.com/ (Heatmaps tab) for the visual.",
           "- Automated proxies in this report: scroll depth, dead clicks, rage clicks, quickback clicks.", ""]
    snapshot = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "date": today, "days": days,
        "traffic": {"sessions": sessions, "bot_sessions": bots, "users": users, "pages_per_session": pps},
        "pages": rows, "low_traffic": low,
    }
    return "\n".join(md), snapshot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=1, choices=[1, 2, 3])
    ap.add_argument("--out", default="reports")
    ap.add_argument("--env-file", default=os.path.expanduser("~/.hermes/.env"))
    ap.add_argument("--fixture", default="", help="offline JSON test file (live + url responses)")
    args = ap.parse_args()

    today = datetime.now(timezone.utc).date().isoformat()
    outdir = os.path.join(args.out, today)
    os.makedirs(outdir, exist_ok=True)

    if args.fixture:
        fx = json.load(open(args.fixture))
        live, by_url = fx.get("live", []), fx.get("url", [])
    else:
        load_env_file(args.env_file)
        if not os.environ.get("CLARITY_API_TOKEN"):
            load_env_file(".env")
        token = os.environ.get("CLARITY_API_TOKEN", "").strip()
        if not token:
            md = [f"# Clarity Report — {today}", "",
                  "**Not checked** — `CLARITY_API_TOKEN` is not set in the environment or env file.",
                  "", "Add the token to the env file (Clarity → Settings → Data Export → Generate new API token),",
                  "then rerun: `python3 clarity.py --out reports`."]
            os.makedirs(outdir, exist_ok=True)
            open(os.path.join(outdir, "report.md"), "w").write("\n".join(md) + "\n")
            json.dump({"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                       "date": today, "status": "not_checked",
                       "reason": "CLARITY_API_TOKEN missing"}, open(os.path.join(outdir, "snapshot.json"), "w"), indent=2)
            print("\n".join(md))
            return
        try:
            live = call_api(token, args.days)
            by_url = call_api(token, args.days, "URL")
        except Exception as e:  # noqa: BLE001
            md = [f"# Clarity Report — {today}", "", f"**Not checked** — Clarity API error: {e}"]
            open(os.path.join(outdir, "report.md"), "w").write("\n".join(md) + "\n")
            print("\n".join(md))
            return

    md, snap = build_report(live, by_url, args.days, today)
    open(os.path.join(outdir, "report.md"), "w").write(md + "\n")
    json.dump(snap, open(os.path.join(outdir, "snapshot.json"), "w"), indent=2)
    print(md)


if __name__ == "__main__":
    sys.exit(main())
