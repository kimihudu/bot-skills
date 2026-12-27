#!/usr/bin/env python3
"""Daily token usage and cost report from the Hermes state database.

Usage:
  python3 scripts/token_cost_report.py [--db ~/.hermes/state.db] [--out usage.json] [--days 7]

Groups every session by the UTC day of its last activity and sums
input + output + cache read + cache write tokens and the estimated cost in USD.
Writes `usage.json` for the hosted graph header and prints a small table.
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
from datetime import datetime, timezone


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=os.path.expanduser("~/.hermes/state.db"))
    ap.add_argument("--out", default="usage.json")
    ap.add_argument("--days", type=int, default=7)
    args = ap.parse_args()

    db = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    rows = db.execute(
        """select last_activity_at, input_tokens, output_tokens,
                  cache_read_tokens, cache_write_tokens, estimated_cost_usd
           from sessions where last_activity_at is not null"""
    ).fetchall()

    per_day = {}
    for r in rows:
        day = datetime.fromtimestamp(r["last_activity_at"], tz=timezone.utc).strftime("%Y-%m-%d")
        b = per_day.setdefault(day, {
            "date": day, "tokens": 0, "input": 0, "output": 0,
            "cache_read": 0, "cache_write": 0, "cost_usd": 0.0, "sessions": 0,
        })
        b["input"] += r["input_tokens"] or 0
        b["output"] += r["output_tokens"] or 0
        b["cache_read"] += r["cache_read_tokens"] or 0
        b["cache_write"] += r["cache_write_tokens"] or 0
        b["tokens"] = b["input"] + b["output"] + b["cache_read"] + b["cache_write"]
        b["cost_usd"] = round(b["cost_usd"] + (r["estimated_cost_usd"] or 0.0), 6)
        b["sessions"] += 1

    days = [per_day[d] for d in sorted(per_day)][-args.days:]
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    t = per_day.get(today, {
        "date": today, "tokens": 0, "input": 0, "output": 0,
        "cache_read": 0, "cache_write": 0, "cost_usd": 0.0, "sessions": 0,
    })

    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "currency": "USD",
        "today": t,
        "days": days,
        "total": {
            "tokens": sum(d["tokens"] for d in days),
            "cost_usd": round(sum(d["cost_usd"] for d in days), 6),
        },
    }
    with open(args.out, "w") as f:
        json.dump(out, f, indent=2)

    print(f"today {today}: {t['tokens']:,} tokens · ${t['cost_usd']:.2f}")
    for d in days:
        print(f"{d['date']}  {d['tokens']:>13,}  ${d['cost_usd']:.2f}  ({d['sessions']} sessions)")


if __name__ == "__main__":
    main()
