#!/usr/bin/env python3
"""Daily workshop & course tracker for happyhandspottery.ca (Brampton + Vaughan).

Reads a raw browser capture (see capture_snippet.js) of the two studio listing
pages plus each product page, normalises it, writes:

  reports/<date>/report.md   daily report (counts, price stats, changes)
  reports/<date>/snapshot.json   full normalised catalog for that day
  index.md                   living index: counts, price stats, history, catalog
  index.json                 machine-readable version of index.md

Usage:
  python3 jobs/workshops-courses/track.py --capture raw.json \
      --out jobs/workshops-courses/reports \
      --index jobs/workshops-courses/index.md \
      --index-json jobs/workshops-courses/index.json

Capture shape:
{"captured_at": "...", "locations": {"brampton": {"workshops": [rec...], "courses": [rec...]}, "vaughan": {...}}}
where rec = {url, status, name, price_spans, short}
"""
from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import re
import statistics
import sys

LOCATION_LABELS = {
    "brampton": "Brampton (Downtown)",
    "vaughan": "Vaughan (VMC)",
}
LOCATION_SITES = {
    "brampton": "https://bra.happyhandspottery.ca",
    "vaughan": "https://vau.happyhandspottery.ca",
}
MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
DATE_RE = re.compile(r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?", re.I)


def money(s):
    m = re.search(r"([\d,]+(?:\.\d{2})?)", str(s or ""))
    return float(m.group(1).replace(",", "")) if m else None


def fmt_money(v):
    return f"${v:,.2f}" if v is not None else "—"


def parse_first_date(text, fallback_year=None):
    """First calendar date in a text like 'Jan 8th – Feb 12th, 2027'."""
    if not text:
        return None
    m = DATE_RE.search(text)
    if not m:
        return None
    month = MONTHS[m.group(1)[:3].title()]
    day = int(m.group(2))
    tail = text[m.end():]
    y = re.search(r"(20\d{2})", tail)
    year = int(y.group(1)) if y else fallback_year
    if not year:
        return None
    try:
        return datetime.date(year, month, day).isoformat()
    except ValueError:
        return None


def normalise(rec, location, kind):
    url = rec.get("url", "")
    name = " ".join((rec.get("name") or url.rstrip("/").rsplit("/", 1)[-1]).split())
    short = " ".join((rec.get("short") or "").split())
    age_m = re.search(r"Age:\s*([^|]+?)\s*\|", short)
    age = age_m.group(1).strip() if age_m else ""
    age_nums = [int(n) for n in re.findall(r"\d+", age)]
    audience = "Kids" if age_nums and min(age_nums) < 16 else "Adult"
    sched_m = re.search(r"Age:\s*[^|]*\|\s*(.*?)\s*Date:", short)
    schedule = sched_m.group(1).strip() if sched_m else ""
    dates = short.split("Date:", 1)[1].strip() if "Date:" in short else ""
    if dates.endswith("Date:"):
        dates = dates[:-5].strip()
    spans = rec.get("price_spans") or []
    prices = [money(s) for s in spans]
    prices = [p for p in prices if p is not None]
    regular = prices[0] if prices else None
    final = prices[-1] if prices else None
    discount = round((regular - final) / regular * 100, 1) if regular and final and regular > final else 0.0
    return {
        "name": name,
        "url": url,
        "location": location,
        "type": kind,          # "workshops" | "courses"
        "audience": audience,
        "age": age,
        "schedule": schedule,
        "dates": dates,
        "first_date": parse_first_date(dates, fallback_year=2027),
        "price": final,
        "regular_price": regular,
        "discount_pct": discount,
        "status": rec.get("status"),
        "short": short,
    }


def price_stats(items):
    ps = sorted(p["price"] for p in items if p.get("price") is not None)
    if not ps:
        return {"count": 0, "min": None, "max": None, "mean": None, "median": None, "sum": 0.0,
                "discounted": 0}
    return {
        "count": len(ps),
        "min": ps[0],
        "max": ps[-1],
        "mean": round(sum(ps) / len(ps), 2),
        "median": round(statistics.median(ps), 2),
        "sum": round(sum(ps), 2),
        "discounted": sum(1 for p in items if (p.get("discount_pct") or 0) > 0),
    }


def location_block(location, raw):
    products = []
    for kind in ("workshops", "courses"):
        seen = set()
        for rec in raw.get(kind, []):
            if rec.get("url") in seen:
                continue
            seen.add(rec.get("url"))
            products.append(normalise(rec, location, kind))
    counts = {
        "workshops": sum(1 for p in products if p["type"] == "workshops"),
        "courses": sum(1 for p in products if p["type"] == "courses"),
    }
    counts["total"] = counts["workshops"] + counts["courses"]
    counts["kids"] = sum(1 for p in products if p["audience"] == "Kids")
    counts["adult"] = counts["total"] - counts["kids"]
    prices = {
        "workshops": price_stats([p for p in products if p["type"] == "workshops"]),
        "courses": price_stats([p for p in products if p["type"] == "courses"]),
        "all": price_stats(products),
    }
    return {
        "label": LOCATION_LABELS.get(location, location.title()),
        "site": LOCATION_SITES.get(location, ""),
        "counts": counts,
        "prices": prices,
        "products": products,
    }


def load_previous(reports_dir, today):
    prev = None
    for p in sorted(reports_dir.glob("*/snapshot.json")):
        if p.parent.name >= today:
            continue
        try:
            snap = json.loads(p.read_text())
        except Exception:
            continue
        if prev is None or snap.get("date", "") >= prev.get("date", ""):
            prev = snap
    return prev


def diff(prev, cur):
    if not prev:
        return {"first_run": True}
    old = {}
    for loc, block in prev.get("locations", {}).items():
        for p in block.get("products", []):
            old[p["url"]] = p
    new = {}
    for loc, block in cur["locations"].items():
        for p in block["products"]:
            new[p["url"]] = p
    added = [p for u, p in new.items() if u not in old]
    removed = [p for u, p in old.items() if u not in new]
    changed = []
    for u, p in new.items():
        o = old.get(u)
        if not o:
            continue
        fields = {}
        for k in ("price", "regular_price", "dates", "name", "audience", "schedule"):
            if o.get(k) != p.get(k):
                fields[k] = {"from": o.get(k), "to": p.get(k)}
        if fields:
            changed.append({"name": p["name"], "url": u, "location": p["location"],
                            "type": p["type"], "fields": fields})
    return {"first_run": False, "added": added, "removed": removed, "changed": changed}


def cell(s):
    return str(s or "—").replace("|", "·").replace("\n", " ").strip()


def table_rows(products):
    lines = []
    for p in products:
        lines.append(
            f"| [{cell(p['name'])}]({p['url']}) | {cell(p['audience'])} ({cell(p['age'])}) | "
            f"{cell(p['schedule'])} | {cell(p['dates'])} | {fmt_money(p['price'])} | "
            f"{fmt_money(p['regular_price']) if p['discount_pct'] else '—'} |"
        )
    return lines


def render_report(snap, prev_snap):
    date = snap["date"]
    locs = snap["locations"]
    d = diff(prev_snap, snap)
    out = []
    out.append("# Workshops & courses — Happy Hands Pottery")
    out.append("")
    out.append(f"Run: {date} (UTC) · method: real browser capture of both studio listing pages + every product page · read-only")
    out.append("")
    out.append("## Counts by location")
    out.append("")
    out.append("| Location | Workshops | Courses | Total | Kids | Adult | Avg workshop | Avg course | Catalog value |")
    out.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for key in ("brampton", "vaughan"):
        b = locs[key]
        c = b["counts"]
        pw = b["prices"]["workshops"]
        pc = b["prices"]["courses"]
        out.append(
            f"| {b['label']} | {c['workshops']} | {c['courses']} | {c['total']} | {c['kids']} | {c['adult']} | "
            f"{fmt_money(pw['mean'])} | {fmt_money(pc['mean'])} | {fmt_money(b['prices']['all']['sum'])} |"
        )
    t = snap["totals"]
    out.append(
        f"| **All locations** | **{t['workshops']}** | **{t['courses']}** | **{t['total']}** | **{t['kids']}** | "
        f"**{t['adult']}** | — | — | **{fmt_money(t['value'])}** |"
    )
    out.append("")
    out.append("## Price stats")
    out.append("")
    out.append("| Location · type | Count | Min | Median | Mean | Max | Sum | Discounted |")
    out.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for key in ("brampton", "vaughan"):
        b = locs[key]
        for kind, label in (("workshops", "Workshops"), ("courses", "Courses")):
            s = b["prices"][kind]
            out.append(
                f"| {b['label']} · {label} | {s['count']} | {fmt_money(s['min'])} | {fmt_money(s['median'])} | "
                f"{fmt_money(s['mean'])} | {fmt_money(s['max'])} | {fmt_money(s['sum'])} | {s['discounted']} |"
            )
    out.append("")
    out.append("## Changes since previous run")
    out.append("")
    if d.get("first_run"):
        out.append("First run — no previous snapshot to compare. Baseline saved.")
        out.append("")
    else:
        added, removed, changed = d["added"], d["removed"], d["changed"]
        out.append(f"- Added: **{len(added)}** · Removed: **{len(removed)}** · Changed: **{len(changed)}**")
        out.append("")
        if added:
            out.append("### Added")
            for p in added:
                out.append(f"- {LOCATION_LABELS.get(p['location'], p['location'])} · {p['type'][:-1].title()} — "
                           f"[{p['name']}]({p['url']}) · {fmt_money(p['price'])} · {p['dates'] or '—'}")
            out.append("")
        if removed:
            out.append("### Removed")
            for p in removed:
                out.append(f"- {LOCATION_LABELS.get(p['location'], p['location'])} · {p['type'][:-1].title()} — "
                           f"[{p['name']}]({p['url']})")
            out.append("")
        if changed:
            out.append("### Changed")
            for c in changed:
                bits = []
                for k, v in c["fields"].items():
                    if k in ("price", "regular_price"):
                        bits.append(f"{k}: {fmt_money(v['from'])} → {fmt_money(v['to'])}")
                    else:
                        bits.append(f"{k}: {v['from']} → {v['to']}")
                out.append(f"- {LOCATION_LABELS.get(c['location'], c['location'])} — [{c['name']}]({c['url']}) — "
                           + "; ".join(bits))
            out.append("")
    out.append("## Full catalog")
    out.append("")
    out.append("The complete per-location workshop and course listing lives in the living index: "
               "[`jobs/workshops-courses/index.md`](../../index.md).")
    out.append("")
    out.append("### Next starts (upcoming, first 5 per location)")
    out.append("")
    for key in ("brampton", "vaughan"):
        items = sorted(
            [p for p in locs[key]["products"] if p.get("first_date") and p["first_date"] >= date],
            key=lambda p: (p["first_date"], p["type"], p["name"]))
        out.append(f"**{locs[key]['label']}**")
        out.append("")
        for p in items[:5]:
            out.append(f"- {p['first_date']} · {p['type'][:-1].title()} · [{p['name']}]({p['url']}) · {fmt_money(p['price'])}")
        if not items:
            out.append("- none")
        out.append("")
    stale = []
    for key in ("brampton", "vaughan"):
        for p in locs[key]["products"]:
            if p.get("first_date") and p["first_date"] < date:
                stale.append(p)
    out.append(f"### Past-dated listings ({len(stale)})")
    out.append("")
    if stale:
        out.append("Listed start date is before today — likely stale year/date on the product page; verify with the studio.")
        out.append("")
        for p in sorted(stale, key=lambda p: (p["location"], p["first_date"])):
            out.append(f"- {p['location'].title()} · {p['type'][:-1].title()} · listed {p['dates']} — [{p['name']}]({p['url']})")
    else:
        out.append("None.")
    out.append("")
    return "\n".join(out) + "\n", d


def render_index(snap, history):
    date = snap["date"]
    locs = snap["locations"]
    out = []
    out.append("# Workshop & course index — Happy Hands Pottery")
    out.append("")
    out.append(f"**Updated:** {snap['generated_at']} · **Latest run:** {date} · daily job `Workshops & courses` "
               "(`jobs/workshops-courses/`)")
    out.append("")
    out.append("Source: studio listing pages "
               "[Brampton workshops](https://bra.happyhandspottery.ca/one-day-workshop-drawing-painting-pottery-for-all-ages-in-brampton), "
               "[Vaughan workshops](https://vau.happyhandspottery.ca/one-day-workshop-drawing-painting-pottery-for-all-ages-in-vaughan), "
               "[Brampton courses](https://bra.happyhandspottery.ca/best-pottery-and-art-classes-in-brampton), "
               "[Vaughan courses](https://vau.happyhandspottery.ca/best-pottery-and-art-classes-in-vaughan).")
    out.append("")
    out.append("## Current counts")
    out.append("")
    out.append("| Location | Workshops | Courses | Total | Kids | Adult | Avg workshop | Avg course | Catalog value |")
    out.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for key in ("brampton", "vaughan"):
        b = locs[key]
        c = b["counts"]
        out.append(
            f"| {b['label']} | {c['workshops']} | {c['courses']} | {c['total']} | {c['kids']} | {c['adult']} | "
            f"{fmt_money(b['prices']['workshops']['mean'])} | {fmt_money(b['prices']['courses']['mean'])} | "
            f"{fmt_money(b['prices']['all']['sum'])} |"
        )
    t = snap["totals"]
    out.append(
        f"| **All locations** | **{t['workshops']}** | **{t['courses']}** | **{t['total']}** | **{t['kids']}** | "
        f"**{t['adult']}** | — | — | **{fmt_money(t['value'])}** |"
    )
    out.append("")
    out.append("## Price stats")
    out.append("")
    out.append("| Location · type | Count | Min | Median | Mean | Max | Sum | Discounted |")
    out.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for key in ("brampton", "vaughan"):
        b = locs[key]
        for kind, label in (("workshops", "Workshops"), ("courses", "Courses")):
            s = b["prices"][kind]
            out.append(
                f"| {b['label']} · {label} | {s['count']} | {fmt_money(s['min'])} | {fmt_money(s['median'])} | "
                f"{fmt_money(s['mean'])} | {fmt_money(s['max'])} | {fmt_money(s['sum'])} | {s['discounted']} |"
            )
    out.append("")
    out.append("## Daily history")
    out.append("")
    out.append("| Date | Brampton workshops | Brampton courses | Vaughan workshops | Vaughan courses | Total | Catalog value |")
    out.append("|---|---:|---:|---:|---:|---:|---:|")
    for h in history:
        hb = h["locations"].get("brampton", {}).get("counts", {})
        hv = h["locations"].get("vaughan", {}).get("counts", {})
        out.append(
            f"| {h['date']} | {hb.get('workshops', 0)} | {hb.get('courses', 0)} | {hv.get('workshops', 0)} | "
            f"{hv.get('courses', 0)} | {h['totals']['total']} | {fmt_money(h['totals']['value'])} |"
        )
    out.append("")
    for key in ("brampton", "vaughan"):
        b = locs[key]
        out.append(f"## {b['label']} — {b['counts']['total']} listings")
        out.append("")
        out.append(f"Site: {b['site']} · {b['counts']['workshops']} workshops · {b['counts']['courses']} courses")
        out.append("")
        for kind, label in (("workshops", "Workshops"), ("courses", "Courses")):
            items = [p for p in b["products"] if p["type"] == kind]
            items.sort(key=lambda p: (p.get("first_date") or "9999", p["name"]))
            out.append(f"### {label} ({len(items)})")
            out.append("")
            out.append("| Name | Ages | Schedule | Dates | Price | Regular |")
            out.append("|---|---|---|---|---:|---:|")
            out.extend(table_rows(items))
            out.append("")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--capture", required=True)
    ap.add_argument("--out", required=True, help="reports dir")
    ap.add_argument("--index", required=True, help="index.md path")
    ap.add_argument("--index-json", required=True, help="index.json path")
    ap.add_argument("--date", default="", help="override run date (YYYY-MM-DD, UTC)")
    args = ap.parse_args()

    raw = json.loads(pathlib.Path(args.capture).read_text())
    now = datetime.datetime.now(datetime.timezone.utc)
    date = args.date or now.date().isoformat()
    reports_dir = pathlib.Path(args.out)
    prev_snap = load_previous(reports_dir, date)

    locations = {}
    for loc in ("brampton", "vaughan"):
        if loc not in raw.get("locations", {}):
            sys.exit(f"capture missing location: {loc}")
        locations[loc] = location_block(loc, raw["locations"][loc])

    totals = {
        "workshops": sum(v["counts"]["workshops"] for v in locations.values()),
        "courses": sum(v["counts"]["courses"] for v in locations.values()),
        "kids": sum(v["counts"]["kids"] for v in locations.values()),
        "adult": sum(v["counts"]["adult"] for v in locations.values()),
    }
    totals["total"] = totals["workshops"] + totals["courses"]
    totals["value"] = round(sum(v["prices"]["all"]["sum"] for v in locations.values()), 2)

    snap = {
        "date": date,
        "generated_at": now.isoformat(timespec="seconds"),
        "method": "real browser capture (Vercel checkpoint bypassed by browser); product pages parsed",
        "locations": locations,
        "totals": totals,
    }

    day_dir = reports_dir / date
    day_dir.mkdir(parents=True, exist_ok=True)
    report_md, d = render_report(snap, prev_snap)
    (day_dir / "report.md").write_text(report_md)
    (day_dir / "snapshot.json").write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n")

    # rebuild history from snapshots (including today)
    history = []
    for p in sorted(reports_dir.glob("*/snapshot.json")):
        try:
            s = json.loads(p.read_text())
        except Exception:
            continue
        history.append(s)
    history.sort(key=lambda s: s.get("date", ""))
    if not any(s.get("date") == date for s in history):
        history.append(snap)

    index_md = render_index(snap, history)
    pathlib.Path(args.index).write_text(index_md)
    index_json = {
        "updated": snap["generated_at"],
        "latest_date": date,
        "counts": {k: v["counts"] for k, v in locations.items()},
        "prices": {k: v["prices"] for k, v in locations.items()},
        "totals": totals,
        "history": [
            {
                "date": s["date"],
                "counts": {k: v["counts"] for k, v in s.get("locations", {}).items()},
                "totals": s.get("totals", {}),
            }
            for s in history
        ],
        "catalog": {k: v["products"] for k, v in locations.items()},
    }
    pathlib.Path(args.index_json).write_text(json.dumps(index_json, indent=2, ensure_ascii=False) + "\n")

    print(f"{date} · Brampton {locations['brampton']['counts']['workshops']}w/{locations['brampton']['counts']['courses']}c · "
          f"Vaughan {locations['vaughan']['counts']['workshops']}w/{locations['vaughan']['counts']['courses']}c · "
          f"total {totals['total']}")
    if d.get("first_run"):
        print("changes: first run")
    else:
        print(f"changes: +{len(d['added'])} -{len(d['removed'])} ~{len(d['changed'])}")
    print(f"report: {day_dir / 'report.md'}")
    print(f"index:  {args.index}")


if __name__ == "__main__":
    main()
