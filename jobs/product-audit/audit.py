#!/usr/bin/env python3
"""Daily product audit for Happy Hands: pricing + product information.

Scans the product pages of both studios (live fetch or --html-cache), extracts price,
Product schema, image alt text, description length and dated titles, flags problems and
writes reports/<date>/report.md + snapshot.json. Diffs prices against the previous
snapshot when one exists.

Usage:
  python3 audit.py --config locations.json --out reports
  python3 audit.py --config locations.json --out reports --html-cache /path/to/cache
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
HDRS = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8"}

CACHE = {}
CACHE_DIR = ""

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
DATE_RE = re.compile(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+"
                     r"(\d{1,2})(?:st|nd|rd|th)?,?\s*(\d{4})", re.I)
PRICE_RE = re.compile(r"\$\s?([\d][\d,]*(?:\.\d{2})?)")


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1 = []
        self.imgs = []
        self.jsonld = []
        self.text = []
        self._h = False
        self._hb = []
        self._ld = False
        self._ldb = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1":
            self._h = True
            self._hb = []
        elif tag == "img":
            self.imgs.append(a.get("alt") or "")
        elif tag in ("script", "style"):
            self._skip += 1
            if tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
                self._ld = True
                self._ldb = []

    def handle_endtag(self, tag):
        if tag == "h1" and self._h:
            self._h = False
            self.h1.append(" ".join("".join(self._hb).split()))
        elif tag in ("script", "style"):
            self._skip = max(0, self._skip - 1)
            if tag == "script" and self._ld:
                self._ld = False
                self.jsonld.append("".join(self._ldb))

    def handle_data(self, data):
        if self._h:
            self._hb.append(data)
        elif self._ld:
            self._ldb.append(data)
        elif self._skip == 0:
            self.text.append(data)


def load_cache(path):
    global CACHE, CACHE_DIR
    if not path:
        return
    idx = os.path.join(path, "index.json")
    if not os.path.exists(idx):
        return
    CACHE_DIR = path
    CACHE = json.load(open(idx)).get("pages", {})


def fetch(url, timeout=20):
    c = CACHE.get(url)
    if c:
        try:
            with open(os.path.join(CACHE_DIR, c["file"]), encoding="utf-8", errors="ignore") as f:
                return {"status": c.get("status", 200), "text": f.read()}
        except OSError:
            pass
    try:
        r = requests.get(url, headers=HDRS, timeout=timeout)
        return {"status": r.status_code, "text": r.text}
    except Exception:  # noqa: BLE001
        return {"status": None, "text": ""}


def find_products(cache_keys):
    urls = sorted({u for u in cache_keys if "/product/" in u and CACHE.get(u, {}).get("status") == 200})
    return urls


def json_types(blobs):
    types = set()

    def walk(n):
        if isinstance(n, dict):
            t = n.get("@type")
            if isinstance(t, str):
                types.add(t)
            elif isinstance(t, list):
                types.update(x for x in t if isinstance(x, str))
            for v in n.values():
                walk(v)
        elif isinstance(n, list):
            for v in n:
                walk(v)

    for b in blobs:
        try:
            walk(json.loads(b))
        except Exception:  # noqa: BLE001
            continue
    return types


def ld_price(blobs):
    for b in blobs:
        try:
            data = json.loads(b)
        except Exception:  # noqa: BLE001
            continue

        def walk(n):
            if isinstance(n, dict):
                offers = n.get("offers")
                if isinstance(offers, dict):
                    p = offers.get("price")
                    if p is not None:
                        return str(p)
                if isinstance(offers, list):
                    for o in offers:
                        if isinstance(o, dict) and o.get("price") is not None:
                            return str(o["price"])
                for v in n.values():
                    r = walk(v)
                    if r:
                        return r
            elif isinstance(n, list):
                for v in n:
                    r = walk(v)
                    if r:
                        return r
            return None

        r = walk(data)
        if r:
            return r
    return None


def audit_product(url, today):
    r = fetch(url)
    p = Page()
    p.feed(r["text"])
    name = p.h1[0] if p.h1 else "(no H1)"
    types = json_types(p.jsonld)
    price = ld_price(p.jsonld)
    if not price:
        m = PRICE_RE.search(" ".join(p.text))
        price = m.group(1).replace(",", "") if m else None
    alt_missing = [i for i in p.imgs if not (i and i.strip())]
    body = " ".join(" ".join(p.text).split())
    flags = []
    if not price:
        flags.append("price missing")
    if "Product" not in types:
        flags.append("no Product JSON-LD")
    if p.imgs and len(alt_missing) / len(p.imgs) > 0.1:
        flags.append(f"{len(alt_missing)}/{len(p.imgs)} images without alt")
    if len(body) < 400:
        flags.append("description short (<400 chars)")
    m = DATE_RE.search(name + " " + body[:1500])
    date_txt, expired = None, False
    if m:
        d = datetime(int(m.group(3)), MONTHS[m.group(1)[:3].lower()], int(m.group(2)), tzinfo=timezone.utc)
        date_txt = d.strftime("%Y-%m-%d")
        expired = d.date() < today
        if expired:
            flags.append(f"dated {date_txt} is in the past")
    return {
        "url": url, "name": name, "price": price, "types": sorted(types),
        "images": len(p.imgs), "images_missing_alt": len(alt_missing),
        "description_chars": len(body), "date": date_txt, "expired": expired,
        "flags": flags, "status": r["status"],
    }


def previous_prices(outdir):
    snaps = sorted(glob.glob(os.path.join(outdir, "20*", "snapshot.json")))
    if not snaps:
        return {}
    try:
        data = json.load(open(snaps[-1]))
        return {p["url"]: p.get("price") for p in data.get("products", [])}
    except Exception:  # noqa: BLE001
        return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="locations.json")
    ap.add_argument("--out", default="reports")
    ap.add_argument("--html-cache", default="")
    args = ap.parse_args()
    load_cache(args.html_cache)

    today = datetime.now(timezone.utc).date()
    stamp = today.isoformat()
    outdir = os.path.join(args.out, stamp)
    os.makedirs(outdir, exist_ok=True)

    urls = find_products(CACHE.keys())
    if not urls:
        print("no product pages found (cache empty and live fetch not configured)", file=sys.stderr)

    prev = previous_prices(args.out)
    products = [audit_product(u, today) for u in urls]

    changes = []
    for p in products:
        old = prev.get(p["url"])
        if old is not None and p["price"] and str(old) != str(p["price"]):
            changes.append({"url": p["url"], "name": p["name"], "from": old, "to": p["price"]})

    total_flags = sum(len(p["flags"]) for p in products)
    md = [f"# Product Audit — {stamp}", "",
          f"Products scanned: **{len(products)}** · flags: **{total_flags}** · price changes: **{len(changes)}**", "",
          "## Products", "",
          "| Product | Price | Schema | Alt missing | Desc chars | Date | Flags |",
          "|---|---|---|---|---|---|---|"]
    for p in products:
        md.append(f"| {p['name'][:60]} | ${p['price'] or '—'} | "
                  f"{'Product' if 'Product' in p['types'] else '—'} | "
                  f"{p['images_missing_alt']}/{p['images']} | {p['description_chars']} | "
                  f"{p['date'] or '—'} | {', '.join(p['flags']) or 'ok'} |")
    md += ["", "## Price changes since last snapshot", ""]
    if changes:
        for c in changes:
            md.append(f"- {c['name']}: ${c['from']} → ${c['to']} ({c['url']})")
    else:
        md.append("- none")
    md += ["", "## Actions", ""]
    acts = []
    for p in products:
        for f in p["flags"]:
            pri = "High" if ("price" in f or "expired" in f or "Product JSON-LD" in f) else "Medium"
            acts.append(f"- **{pri}** — {p['name']}: {f} ({p['url']})")
    md += acts or ["- Nothing flagged."]
    md.append("")
    with open(os.path.join(outdir, "report.md"), "w") as f:
        f.write("\n".join(md))
    with open(os.path.join(outdir, "snapshot.json"), "w") as f:
        json.dump({"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                   "date": stamp, "products": products, "price_changes": changes}, f, indent=2)
    print("\n".join(md))


if __name__ == "__main__":
    main()
