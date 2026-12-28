#!/usr/bin/env python3
"""Happy Hands Local SEO & GBP Grader (v1).

Config-driven CLI: scans each studio's website, optionally Google Places (New) and
PageSpeed Insights, scores five PRD modules (GBP 30, Website 25, Competitors 20,
Keywords 15, Reviews 10) plus an AEO extension (15) and writes a Markdown report
plus a JSON snapshot. The Online Health Score is normalised to 100 over whatever
was measured.

Usage:
  python3 grader.py --config locations.json --out reports

Key env vars (optional; modules needing them are marked "Not checked" when absent):
  GOOGLE_MAPS_API_KEY   Places API (New) + PageSpeed Insights
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
HDRS = {"User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-CA,en;q=0.9"}
ASSET_EXT = (".pdf", ".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".zip",
             ".mp4", ".css", ".js", ".ico")
SLUG_HINTS = {
    "pottery": ["pottery"],
    "watercolour": ["watercolour", "watercolor"],
    "kids art": ["kids"],
    "date night": ["date-night", "date_night", "datenight"],
    "team building": ["team-building", "team-building-events"],
    "gift cards": ["gift"],
}


def load_env_file(path):
    """Load KEY=VALUE lines from an env file without overriding the real environment."""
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


# --------------------------------------------------------------------------- HTML

class PageParser(HTMLParser):
    """Collects the on-page signals the grader needs."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.meta = {}
        self.h1s = []
        self.h2h3 = []
        self.imgs = []
        self.links = []
        self.jsonld = []
        self.text = []
        self._in_title = False
        self._in_h1 = False
        self._h1buf = []
        self._in_h = False
        self._hbuf = []
        self._in_ld = False
        self._ldbuf = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self._in_title = True
        elif tag == "h1":
            self._in_h1 = True
            self._h1buf = []
        elif tag in ("h2", "h3"):
            self._in_h = True
            self._hbuf = []
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")
        elif tag == "img":
            self.imgs.append(a.get("alt"))
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag in ("script", "style"):
            self._skip += 1
            if tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
                self._in_ld = True
                self._ldbuf = []

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "h1":
            self._in_h1 = False
            self.h1s.append(" ".join("".join(self._h1buf).split()))
            self._h1buf = []
        elif tag in ("h2", "h3") and self._in_h:
            self._in_h = False
            self.h2h3.append(" ".join("".join(self._hbuf).split()))
            self._hbuf = []
        elif tag in ("script", "style"):
            self._skip = max(0, self._skip - 1)
            if tag == "script" and self._in_ld:
                self._in_ld = False
                self.jsonld.append("".join(self._ldbuf))
                self._ldbuf = []

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        elif self._in_h1:
            self._h1buf.append(data)
        elif self._in_h:
            self._hbuf.append(data)
        elif self._in_ld:
            self._ldbuf.append(data)
        elif self._skip == 0:
            self.text.append(data)


def jsonld_types(blobs):
    """Recursively collect @type values from JSON-LD blobs."""
    types = set()

    def walk(node):
        if isinstance(node, dict):
            t = node.get("@type")
            if isinstance(t, str):
                types.add(t)
            elif isinstance(t, list):
                types.update(x for x in t if isinstance(x, str))
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    for blob in blobs:
        try:
            walk(json.loads(blob))
        except Exception:
            continue
    return types


# ------------------------------------------------------------------------ fetching

CACHE = {}
CACHE_DIR = ""


def load_cache(path):
    """Load a browser-captured HTML cache: <path>/index.json + <path>/files/*."""
    global CACHE, CACHE_DIR
    if not path:
        return
    idx = os.path.join(path, "index.json")
    if not os.path.exists(idx):
        return
    CACHE_DIR = path
    try:
        CACHE = json.load(open(idx)).get("pages", {})
    except Exception:  # noqa: BLE001
        CACHE = {}


def fetch(url, timeout):
    c = CACHE.get(url)
    if c:
        try:
            fn = os.path.join(CACHE_DIR, c["file"])
            with open(fn, encoding="utf-8", errors="ignore") as f:
                return {"url": c.get("final_url", url), "status": c.get("status", 200),
                        "text": f.read()}
        except OSError:
            pass
    try:
        r = requests.get(url, headers=HDRS, timeout=timeout)
        return {"url": r.url, "status": r.status_code, "text": r.text}
    except Exception as e:  # noqa: BLE001
        return {"url": url, "status": None, "text": "", "error": str(e)[:200]}


def crawl(start, max_pages, max_links, timeout):
    origin = urlparse(start).netloc
    seen, queue, pages, blocked = set(), [start], [], None
    links = set()
    while queue and len(pages) < max_pages:
        url = queue.pop(0)
        if url in seen:
            continue
        seen.add(url)
        r = fetch(url, timeout)
        if r["status"] == 429:
            if url == start:
                blocked = url
                break
            continue
        if r["status"] is None or r["status"] >= 500:
            continue
        p = PageParser()
        p.feed(r["text"])
        pages.append({
            "url": url, "status": r["status"], "title": " ".join(p.title.split()),
            "h1": p.h1s, "h2h3": p.h2h3, "meta": p.meta, "imgs": p.imgs, "links": p.links,
            "types": sorted(jsonld_types(p.jsonld)), "jsonld": p.jsonld,
            "text": " ".join(" ".join(p.text).split()),
        })
        for href in p.links:
            full = urljoin(url, href).split("#")[0]
            if urlparse(full).netloc == origin and not full.lower().endswith(ASSET_EXT):
                links.add(full)
                if full not in seen:
                    queue.append(full)
    link_status = {}
    for l in sorted(links)[:max_links]:
        c = CACHE.get(l)
        if c:
            link_status[l] = c.get("status", 200)
            continue
        try:
            rr = requests.head(l, headers=HDRS, timeout=timeout, allow_redirects=True)
            if rr.status_code in (405, 501):
                rr = requests.get(l, headers=HDRS, timeout=timeout)
            link_status[l] = rr.status_code
        except Exception:  # noqa: BLE001
            link_status[l] = None
    return {"start": start, "pages": pages, "links": link_status, "blocked": blocked}


# ---------------------------------------------------------------------- google apis

def places_search(query, api_key, page_size=5):
    url = "https://places.googleapis.com/v1/places:searchText"
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": api_key,
        "X-Goog-FieldMask": ("places.id,places.displayName,places.formattedAddress,"
                             "places.nationalPhoneNumber,places.websiteUri,places.rating,"
                             "places.userRatingCount,places.primaryType,places.types,"
                             "places.regularOpeningHours,places.photos,places.reviews"),
    }
    try:
        r = requests.post(url, json={"textQuery": query, "pageSize": page_size},
                          headers=headers, timeout=30)
        if r.status_code != 200:
            return None, f"HTTP {r.status_code}: {r.text[:160]}"
        return r.json().get("places", []), None
    except Exception as e:  # noqa: BLE001
        return None, str(e)[:200]


def _psi_err(r):
    try:
        msg = (r.json().get("error") or {}).get("message", "")
    except Exception:  # noqa: BLE001
        msg = r.text[:160]
    return f"HTTP {r.status_code}: {msg or r.text[:160]}".replace("\n", " ")[:220]


def psi_run(url, api_key, strategy, attempts=3):
    """PageSpeed Insights v5 (runPagespeed) with retries on transient 400/403/429 errors."""
    endpoint = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
    base = {"url": url, "strategy": strategy, "category": "performance"}
    last = None
    for i in range(attempts):
        try:
            r = requests.get(endpoint, params=dict(base, key=api_key) if api_key else base, timeout=70)
            if r.status_code == 200:
                return r.json(), None
            last = _psi_err(r)
            if r.status_code in (400, 401, 403, 429) and i < attempts - 1:
                time.sleep(6)
                continue
            return None, last
        except Exception as e:  # noqa: BLE001
            last = str(e)[:200]
            if i < attempts - 1:
                time.sleep(4)
    return None, last


# ------------------------------------------------------------------------- scoring

class Collector:
    def __init__(self):
        self.checks = []

    def add(self, module, cid, label, weight, passed, detail="",
            priority="Medium", fix=""):
        self.checks.append({
            "module": module, "id": cid, "label": label, "weight": weight,
            "passed": bool(passed), "detail": detail, "priority": priority, "fix": fix,
        })


def score_website(col, crawl_data, psi_ok, psi_desktop=None):
    pages = crawl_data["pages"]
    if crawl_data["blocked"] or not pages:
        reason = (f"HTTP 429 at {crawl_data['blocked']}" if crawl_data["blocked"]
                  else "no page could be fetched")
        return f"Not checked — {reason}"
    home = pages[0]
    all_types = set(t for p in pages for t in p["types"])
    text_all = " ".join(p["text"] for p in pages).lower()
    links_all = " ".join(l for p in pages for l in p["links"]).lower()

    col.add("website", "https", "HTTPS on every fetched page", 2,
            all(p["url"].startswith("https://") for p in pages))
    col.add("website", "viewport", "Mobile viewport meta", 2,
            "width=device-width" in home["meta"].get("viewport", ""),
            detail=home["meta"].get("viewport", "missing"))
    t = home["title"]
    col.add("website", "title", "Homepage title tag (10–70 chars)", 2, 10 <= len(t) <= 70,
            detail=f"{len(t)} chars: {t[:80]}")
    d = home["meta"].get("description", "")
    col.add("website", "meta_description", "Meta description (50–160 chars)", 2,
            50 <= len(d) <= 160, detail=f"{len(d)} chars")
    col.add("website", "h1", "Exactly one H1 on the homepage", 2, len(home["h1"]) == 1,
            detail=f"{len(home['h1'])} H1: {home['h1'][:2]}")
    imgs = [i for p in pages for i in p["imgs"]]
    with_alt = [i for i in imgs if i and i.strip()]
    ratio = (len(with_alt) / len(imgs)) if imgs else 1.0
    col.add("website", "alt_text", "Images carry alt text (≥90%)", 2, ratio >= 0.9,
            detail=f"{len(with_alt)}/{len(imgs)} images with alt")

    bad = {k: v for k, v in crawl_data["links"].items()
           if v is not None and v != 429 and v >= 400}
    unknown = [k for k, v in crawl_data["links"].items() if v is None or v == 429]
    col.add("website", "broken_links", "No broken links on crawled pages", 4, not bad,
            priority="High", fix="Repair or redirect the failing internal links",
            detail=(", ".join(f"{k} → {v}" for k, v in list(bad.items())[:6])
                    or ("none" + (f" ({len(unknown)} unchecked — 429/errors)" if unknown else ""))))

    lb = bool(all_types & {"LocalBusiness", "PotteryStore", "Store", "Organization",
                           "LocalBusiness"} - {"Organization"}) or bool(all_types & {"LocalBusiness"})
    col.add("website", "schema_local", "LocalBusiness JSON-LD", 3, lb,
            priority="High", fix="Add LocalBusiness JSON-LD with name, address, phone, geo",
            detail=", ".join(sorted(all_types)) or "none found")
    col.add("website", "schema_course", "Course JSON-LD", 2,
            "Course" in all_types, priority="Medium",
            fix="Add Course schema to workshop/class pages")
    col.add("website", "schema_event", "Event JSON-LD", 2,
            "Event" in all_types, priority="Medium", fix="Add Event schema to event pages")

    cta = any(w in text_all or w in links_all for w in
              ("book now", "book an event", "book a class", "reserve", "book your"))
    col.add("website", "cta", "Booking CTA present", 2, cta,
            priority="Medium", fix="Add a clear 'Book now' CTA above the fold")

    if psi_ok is not None:
        lh = psi_ok.get("lighthouseResult", {}) or {}
        audits = lh.get("audits", {}) or {}
        lcp = (audits.get("largest-contentful-paint", {}) or {}).get("numericValue")
        cls_ = (audits.get("cumulative-layout-shift", {}) or {}).get("numericValue")
        inp = (audits.get("total-blocking-time", {}) or {}).get("numericValue")
        col.add("website", "psi_lcp", "LCP < 2.5 s (mobile lab)", 2,
                lcp is not None and lcp < 2500, detail=f"LCP {lcp} ms")
        col.add("website", "psi_cls", "CLS < 0.1 (mobile lab)", 1,
                cls_ is not None and cls_ < 0.1, detail=f"CLS {cls_}")
        col.add("website", "psi_inp", "TBT proxy for INP < 200 ms", 1,
                inp is not None and inp < 200, detail=f"TBT {inp} ms")
    if psi_desktop is not None:
        lhd = psi_desktop.get("lighthouseResult", {}) or {}
        perf = ((lhd.get("categories", {}) or {}).get("performance", {}) or {}).get("score")
        col.add("website", "psi_desktop", "Desktop performance score ≥ 0.8", 1,
                perf is not None and perf >= 0.8,
                detail=f"{perf}", priority="Medium",
                fix="Improve desktop load speed (images, scripts, next/image sizes)")
    return None


AI_BOTS = ("GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended")


def _robots_blocks_ai(text):
    """Return AI bots that are fully disallowed (User-agent: <bot> + Disallow: /)."""
    blocked, current, disallow_all = [], set(), False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, val = [x.strip() for x in line.split(":", 1)]
        k = key.lower()
        if k == "user-agent":
            if disallow_all and current:
                blocked.extend(current)
            current = {val} if val != "*" else set()
            disallow_all = False
        elif k == "disallow" and val == "/":
            disallow_all = True
    if disallow_all and current:
        blocked.extend(current)
    return sorted(set(b for b in blocked if b in AI_BOTS))


def _term_rx(term):
    words = [re.escape(w) for w in term.lower().split()]
    return re.compile(r"(?<![a-z])" + r"\W+".join(w + r"s?" for w in words) + r"(?![a-z])", re.I)


def _words_present(term, text):
    return all(re.search(r"\b" + re.escape(w) + r"s?\b", text, re.I)
               for w in term.lower().split())


def score_keywords(col, crawl_data, loc):
    """PRD module 4 — Keyword & Content Gaps (15 pts).

    For each configured keyword (2.5 pts): +1 in page title or H1, +0.5 in body copy,
    +1 dedicated landing page whose URL slug names it.
    """
    pages = crawl_data["pages"]
    if crawl_data["blocked"] or not pages:
        return f"Not checked — {('HTTP 429' if crawl_data['blocked'] else 'no pages')}"
    terms = loc.get("keywords") or []
    heads = " ".join((p["title"] + " " + " ".join(p["h1"])) for p in pages).lower()
    body = " ".join(p["text"] for p in pages).lower()
    slugs = " ".join(urlparse(p["url"]).path.lower().replace("-", " ").replace("_", " ")
                     for p in pages)
    for term in terms:
        t = term.lower()
        slug = re.sub(r"[^a-z0-9]+", "_", t)
        rx = _term_rx(term)
        in_head = bool(rx.search(heads)) or _words_present(term, heads)
        in_body = bool(rx.search(body)) or _words_present(term, body)
        hints = SLUG_HINTS.get(t, [t.replace(" ", "-")])
        has_page = any(h.replace("-", " ") in slugs or h in slugs for h in hints)
        col.add("keywords", f"kw_{slug}_head", f"'{term}' in a page title or H1", 1.0, in_head,
                priority="Medium", fix=f"Work '{term}' into a page title or H1")
        col.add("keywords", f"kw_{slug}_body", f"'{term}' in body copy", 0.5, in_body,
                priority="Low", fix=f"Mention '{term}' in the page copy")
        col.add("keywords", f"kw_{slug}_page", f"Dedicated landing page for '{term}'", 1.0,
                has_page, priority="High",
                fix=f"Create a dedicated landing page whose URL names '{term}'")
    return None


AI_BOTS = ("GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended")


def _robots_blocks_ai(text):
    """Return AI bots that are fully disallowed (User-agent: <bot> + Disallow: /)."""
    blocked, current, disallow_all = [], set(), False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, val = [x.strip() for x in line.split(":", 1)]
        k = key.lower()
        if k == "user-agent":
            if disallow_all and current:
                blocked.extend(current)
            current = {val} if val != "*" else set()
            disallow_all = False
        elif k == "disallow" and val == "/":
            disallow_all = True
    if disallow_all and current:
        blocked.extend(current)
    return sorted(set(b for b in blocked if b in AI_BOTS))


def score_aeo(col, crawl_data, base_url, timeout):
    """AEO extension (15 pts) — AI-crawler access, llms.txt, FAQ/HowTo schema, question headings,
    sameAs, freshness."""
    pages = crawl_data["pages"]
    if crawl_data["blocked"] or not pages:
        return f"Not checked — {('HTTP 429' if crawl_data['blocked'] else 'no pages')}"
    all_types = set(t for p in pages for t in p["types"])
    jsonld_text = " ".join(" ".join(p.get("jsonld", [])) for p in pages)
    questions = [h for p in pages for h in p.get("h2h3", []) if h.strip().endswith("?")]

    rb = fetch(urljoin(base_url, "/robots.txt"), timeout)
    if rb["status"] in (200, 404):
        if rb["status"] == 404:
            col.add("aeo", "robots_ai", "robots.txt allows AI crawlers", 4, True,
                    detail="no robots.txt — all allowed")
        else:
            blocked = _robots_blocks_ai(rb["text"])
            col.add("aeo", "robots_ai", "robots.txt allows AI crawlers", 4, not blocked,
                    detail=("blocked: " + ", ".join(blocked)) if blocked else "all allowed",
                    priority="High",
                    fix="Remove Disallow / rules for GPTBot, ClaudeBot, PerplexityBot, Google-Extended")

    ll = fetch(urljoin(base_url, "/llms.txt"), timeout)
    if ll["status"] in (200, 404):
        col.add("aeo", "llms_txt", "llms.txt present at site root", 3,
                ll["status"] == 200 and bool(ll["text"].strip()),
                detail=(ll["text"].strip()[:80] if ll["status"] == 200 else "404"),
                priority="Medium", fix="Publish /llms.txt describing the studio and key pages")

    col.add("aeo", "faq_schema", "FAQPage / HowTo JSON-LD", 3,
            bool(all_types & {"FAQPage", "HowTo"}), priority="High",
            fix="Add FAQPage JSON-LD to the class/workshop pages",
            detail=", ".join(sorted(all_types & {"FAQPage", "HowTo"})) or "none found")
    col.add("aeo", "question_headings", "Question-style H2/H3 headings (≥2)", 2,
            len(questions) >= 2, priority="Medium",
            fix="Rewrite section headings as real questions",
            detail=f"{len(questions)} question headings: {questions[:2]}")
    col.add("aeo", "sameas", "sameAs links in JSON-LD", 2,
            '"sameas"' in jsonld_text.lower(), priority="Medium",
            fix="Add sameAs URLs (GBP, Instagram, Facebook) to the Organization/LocalBusiness schema")
    col.add("aeo", "freshness", "dateModified / datePublished in JSON-LD", 1,
            bool(re.search(r"datemodified|datepublished", jsonld_text, re.I)),
            priority="Low", fix="Add dateModified/datePublished to the structured data")
    return None


def score_gbp(col, loc, place, api_ok):
    if api_ok is None:
        return "Not checked — no GOOGLE_MAPS_API_KEY"
    if not place:
        return "Not checked — studio not found in Places results"
    nap = loc["nap"]

    def norm(s):
        return " ".join((s or "").lower().replace(",", " ").replace(".", " ").split())

    col.add("gbp", "found", "Studio found in Google Places", 5, True,
            detail=place.get("displayName", {}).get("text", ""))
    name = place.get("displayName", {}).get("text", "")
    col.add("gbp", "nap_name", "Name matches NAP", 3,
            norm(nap["name"]).split()[0] in norm(name))
    phone = place.get("nationalPhoneNumber", "")
    col.add("gbp", "nap_phone", "Phone matches NAP", 3,
            re.sub(r"\D", "", phone)[-10:] == re.sub(r"\D", "", nap["phone"])[-10:],
            detail=f"{phone} vs {nap['phone']}")
    addr = norm(place.get("formattedAddress", ""))

    def _street_ok(street):
        tail = (street or "").split(",")[-1]
        toks = [t for t in re.split(r"\W+", tail.lower())
                if t and t not in ("st", "street", "n", "ave", "avenue", "rd", "road", "unit", "way")]
        unit = re.search(r"unit\s*(\w+)", (street or "").lower())
        ok = all(t in addr for t in toks)
        if unit and unit.group(1) not in addr:
            ok = False
        return ok

    col.add("gbp", "nap_address", "Address matches NAP", 4,
            norm(nap["postal"]) in addr and _street_ok(nap["street"]),
            detail=place.get("formattedAddress", ""),
            priority="High", fix="Match the GBP address to the site NAP exactly")
    site = place.get("websiteUri", "")
    col.add("gbp", "nap_site", "Website URL matches NAP", 3,
            urlparse(site).netloc == urlparse(loc["url"]).netloc,
            detail=site or "missing")
    types = place.get("types", []) or []
    primary = place.get("primaryType", "")
    col.add("gbp", "categories", "Primary + secondary categories set", 5,
            bool(primary) and len(types) >= 2, detail=f"{primary} · {len(types)} types",
            priority="Medium", fix="Set a primary category and relevant secondary categories")
    hours = place.get("regularOpeningHours", {}) or {}
    col.add("gbp", "hours", "Opening hours populated", 3,
            bool(hours.get("weekdayDescriptions")), priority="High",
            fix="Fill opening hours (and holiday hours) in GBP")
    photos = place.get("photos", []) or []
    if photos:
        col.add("gbp", "photos", "Photo count ≥ 10", 2, len(photos) >= 10,
                detail=f"{len(photos)} photos (API returns up to 10)",
                priority="Low", fix="Upload more recent photos to GBP")
    col.add("gbp", "reviews_present", "Reviews present on GBP", 2,
            (place.get("userRatingCount") or 0) > 0)
    return None


def score_competitors(col, queries, api_ok, brand_domain):
    """PRD module 3 — Local Competitor Benchmark (20 pts). Returns (note, table)."""
    if api_ok is None:
        return "Not checked — no GOOGLE_MAPS_API_KEY", {}
    if not queries:
        return "Not checked — no competitor queries configured", {}
    table = {}
    for q in queries:
        res, err = places_search(q, api_ok, page_size=5)
        rows = []
        if err or res is None:
            col.add("competitors", f"q_{q}", f"'{q}' query", 4, False, detail=err or "error")
            table[q] = rows
            continue
        rank = None
        for i, p in enumerate(res, 1):
            site = p.get("websiteUri", "") or ""
            is_ours = bool(brand_domain) and brand_domain in site
            if is_ours and rank is None:
                rank = i
            cats = [p.get("primaryType", "")] + list(p.get("types") or [])
            rows.append({
                "rank": i, "name": (p.get("displayName") or {}).get("text", ""),
                "rating": p.get("rating"), "reviews": p.get("userRatingCount"),
                "categories": [c for c in dict.fromkeys(cats) if c][:4],
                "website": site, "is_studio": is_ours,
            })
        table[q] = rows
        col.add("competitors", f"q_{q}", f"'{q}' in top 5", 4, rank is not None,
                detail=f"studio rank {rank}" if rank else "not in top 5",
                priority="Medium", fix=f"Improve ranking for '{q}'")
        if rows:
            ours = next((r for r in rows if r["is_studio"]), None)
            best_rating = max((r["rating"] or 0) for r in rows)
            best_rev = max((r["reviews"] or 0) for r in rows)
            col.add("competitors", f"q_{q}_rating", f"'{q}' — rating vs top-5 best", 0.5,
                    bool(ours) and (ours["rating"] or 0) >= best_rating - 0.2,
                    detail=(f"ours {ours['rating'] if ours else '—'} vs best {best_rating:g}"))
            col.add("competitors", f"q_{q}_reviews", f"'{q}' — review count vs top-5 best", 0.5,
                    bool(ours) and (ours["reviews"] or 0) >= 0.6 * best_rev,
                    detail=(f"ours {(ours['reviews'] if ours else 0)} vs best {best_rev}"))
    return None, table


REVIEW_STOP = set("the a an and or of to for in on at is it this that with we our you your my i "
                  "had have was were be been very so as but not from are they their them then there "
                  "here all can will just about would could has also more one out up what when".split())


def score_reviews(col, place, api_ok):
    """PRD module 5 — Reviews & Reputation (10 pts). Returns (note, info)."""
    if api_ok is None:
        return "Not checked — no GOOGLE_MAPS_API_KEY", {}
    if not place:
        return "Not checked — studio not found", {}
    rating = place.get("rating") or 0
    count = place.get("userRatingCount") or 0
    reviews = place.get("reviews") or []
    texts = [(r.get("text") or {}).get("text", "") for r in reviews]
    texts = [t for t in texts if t]

    times = []
    for r in reviews:
        pt = r.get("publishTime") or ""
        try:
            times.append(datetime.fromisoformat(pt.replace("Z", "+00:00")))
        except ValueError:
            pass
    per_month = None
    if len(times) >= 2:
        times.sort()
        span = max((times[-1] - times[0]).total_seconds() / 86400, 1)
        per_month = round(len(times) / span * 30, 1)

    counts = {}
    for t in texts:
        for w in re.findall(r"[a-z]{4,}", t.lower()):
            if w not in REVIEW_STOP:
                counts[w] = counts.get(w, 0) + 1
    themes = [w for w, _ in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:8]]

    col.add("reviews", "rating", "Average rating ≥ 4.5", 4, rating >= 4.5,
            detail=f"{rating} ({count} reviews)")
    col.add("reviews", "count", "Review count ≥ 100", 3, count >= 100,
            detail=f"{count} reviews", priority="Medium",
            fix="Ask happy customers for Google reviews")
    if reviews:
        col.add("reviews", "velocity", "Review velocity ≥ 2/month (from returned reviews)", 2,
                per_month is not None and per_month >= 2,
                detail=(f"{per_month}/mo" if per_month is not None else "not enough timestamps"),
                priority="Medium", fix="Send a review request after every class/event")
        col.add("reviews", "recent", "Recent reviews have text", 1, bool(texts),
                detail=f"{len(reviews)} returned")
    return None, {"rating": rating, "count": count, "per_month": per_month,
                  "themes": themes, "returned": len(reviews),
                  "note": "" if reviews else "review text not returned by Places API"}


# ------------------------------------------------------------------------ reporting

def module_table(checks, weights):
    mods = {}
    for c in checks:
        m = mods.setdefault(c["module"], {"earned": 0.0, "max": 0.0})
        m["max"] += c["weight"]
        if c["passed"]:
            m["earned"] += c["weight"]
    out = {}
    for m, v in mods.items():
        total = weights.get(m, v["max"])
        out[m] = {
            "earned": round(v["earned"], 1),
            "measured": round(v["max"], 1),
            "score": round(v["earned"] / v["max"] * total, 1) if v["max"] else 0.0,
            "total": total,
        }
    return out


def location_block(name, checks, notes, weights):
    mods = module_table(checks, weights)
    measured = sum(m["measured"] for m in mods.values())
    earned = sum(m["earned"] for m in mods.values())
    overall = round(earned / measured * 100, 1) if measured else None
    lines = [f"## {name}", ""]
    if overall is None:
        lines += [f"**Online Health Score: not scored** — {len(notes)} modules not checked.", ""]
    else:
        lines += [f"**Online Health Score: {overall} / 100** (measured on {measured:g} of "
                  f"{sum(weights.values()):g} points)", ""]
    lines += ["| Module | Score | Max | Measured |", "|---|---|---|---|"]
    for m in weights:
        if m in mods:
            v = mods[m]
            lines.append(f"| {m} | {v['score']:g} | {v['total']:g} | "
                         f"{v['measured']:g}/{v['total']:g} |")
        else:
            lines.append(f"| {m} | — | {weights[m]} | not checked |")
    lines.append("")
    if notes:
        lines += ["Not checked:"] + [f"- {n}" for n in notes] + [""]
    lines += ["### Checks", ""]
    for c in checks:
        mark = "x" if c["passed"] else " "
        det = f" — {c['detail']}" if c["detail"] else ""
        lines.append(f"- [{mark}] ({c['module']}) {c['label']}{det}")
    lines.append("")
    fails = sorted([c for c in checks if not c["passed"]],
                   key=lambda c: {"High": 0, "Medium": 1, "Low": 2}.get(c["priority"], 3))
    lines += ["### Actions", ""]
    if not fails:
        lines.append("- Nothing failing in the measured checks.")
    for c in fails:
        lines.append(f"- **{c['priority']}** — {c['label']}. {c['fix']}".strip())
    lines.append("")
    return overall, mods, "\n".join(lines), fails


# ----------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="locations.json")
    ap.add_argument("--out", default="reports")
    ap.add_argument("--no-places", action="store_true")
    ap.add_argument("--no-psi", action="store_true")
    ap.add_argument("--html-cache", default="",
                    help="Browser-captured HTML cache directory (index.json + files/)")
    args = ap.parse_args()
    load_cache(args.html_cache)
    for _p in (os.path.expanduser("~/.hermes/.env"), os.path.expanduser("~/.hermes/bot-skills/.env")):
        load_env_file(_p)

    cfg = json.load(open(args.config))
    weights = cfg.get("scoring", {"gbp": 30, "website": 25, "competitors": 20,
                                  "keywords": 15, "aeo": 15, "reviews": 10})
    crawl_cfg = cfg.get("crawl", {})
    max_pages = crawl_cfg.get("max_pages", 12)
    max_links = crawl_cfg.get("max_link_checks", 60)
    timeout = crawl_cfg.get("timeout_seconds", 20)
    key_env = cfg.get("google", {}).get("api_key_env", "GOOGLE_MAPS_API_KEY")
    api_key = os.environ.get(key_env, "").strip() or None

    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y-%m-%d")
    outdir = os.path.join(args.out, stamp)
    os.makedirs(outdir, exist_ok=True)

    snapshot = {"generated_at": now.isoformat(timespec="seconds"), "locations": {}}
    md = [f"# Local SEO & GBP Grader — {stamp}", "",
          f"Config: `{args.config}` · Places/PSI key: "
          f"{'present' if api_key else 'absent (modules marked Not checked)'}", ""]
    blocks = []

    for loc in cfg["locations"]:
        col = Collector()
        notes = []
        cd = crawl(loc["url"], max_pages, max_links, timeout)

        psi_ok = None
        psi_desk = None
        if api_key and not args.no_psi:
            psi_ok, perr = psi_run(loc["url"], api_key, "mobile")
            if perr:
                notes.append(f"website — PageSpeed mobile: {perr}")
            psi_desk, derr = psi_run(loc["url"], api_key, "desktop")
            if derr:
                notes.append(f"website — PageSpeed desktop: {derr}")
        elif not api_key:
            notes.append("website — Core Web Vitals not checked (needs GOOGLE_MAPS_API_KEY for PageSpeed)")

        n = score_website(col, cd, psi_ok, psi_desk)
        if n:
            notes.append(f"website — {n}")
        n = score_keywords(col, cd, loc)
        if n:
            notes.append(f"keywords — {n}")
        notes.append("keywords — GBP services list not checked "
                     "(Places API (New) does not expose GBP services)")
        notes.append(f"keywords — landing-page evidence covers {len(cd['pages'])} crawled pages only")

        n = score_aeo(col, cd, loc["url"], timeout)
        if n:
            notes.append(f"aeo — {n}")

        place = None
        if api_key and not args.no_places:
            q = f"{loc['nap']['name']} {loc['nap']['street']} {loc['nap']['city']}"
            res, err = places_search(q, api_key, 1)
            place = res[0] if res else None
            if err:
                notes.append(f"gbp — Places error: {err}")
        n = score_gbp(col, loc, place, None if not api_key else api_key)
        if n:
            notes.append(f"gbp — {n}")
        if api_key and place:
            notes.append("gbp — holiday hours, GBP posts and product cards not checked "
                         "(Places API (New) does not expose them)")
            if not place.get("photos"):
                notes.append("gbp — photo count not checked: Places API returned no photos for this place")
            if not place.get("reviews"):
                notes.append("reviews — review text/velocity not checked: Places API returned no reviews for this place")
        n, comp = score_competitors(col, loc.get("queries", []),
                                    None if not api_key else api_key,
                                    urlparse(loc["url"]).netloc)
        if n:
            notes.append(f"competitors — {n}")
        n, rev = score_reviews(col, place, None if not api_key else api_key)
        if n:
            notes.append(f"reviews — {n}")

        overall, mods, block, fails = location_block(loc["label"], col.checks, notes, weights)
        blocks.append((loc, overall, mods, block, fails, cd, comp, rev))
        snapshot["locations"][loc["id"]] = {
            "label": loc["label"], "url": loc["url"], "score": overall,
            "modules": mods, "checks": col.checks, "notes": notes,
            "competitors": comp, "reviews": rev,
            "crawl": {"pages": len(cd["pages"]), "links_checked": len(cd["links"]),
                      "blocked": cd["blocked"]},
        }

    md += ["## Scorecard", "", "| Location | Score |", "|---|---|"]
    md += [f"| {loc['label']} | {f'{o:g} / 100' if o is not None else 'not scored'} |"
           for loc, o, *_ in blocks]
    md.append("")

    prev_dir = None
    try:
        for d in sorted(os.listdir(args.out)):
            if (re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) and d < stamp
                    and os.path.exists(os.path.join(args.out, d, "snapshot.json"))):
                prev_dir = d
    except OSError:
        prev_dir = None
    if prev_dir:
        prev = json.load(open(os.path.join(args.out, prev_dir, "snapshot.json")))
        snapshot["previous"] = prev_dir
        md += [f"## Change since {prev_dir}", ""]
        for loc, o, mods, *_ in blocks:
            pl = (prev.get("locations") or {}).get(loc["id"], {})
            po = pl.get("score")
            if o is None or po is None:
                md.append(f"- {loc['label']}: not comparable (previous {po}, now {o})")
                continue
            md.append(f"- {loc['label']}: score {po:g} → {o:g} ({o - po:+g})")
            for m, v in mods.items():
                pm = ((pl.get("modules") or {}).get(m) or {}).get("score")
                if pm is not None:
                    md.append(f"  - {m}: {pm:g} → {v['score']:g} ({v['score'] - pm:+g})")
        md.append("")

    md += ["---", ""]
    for loc, o, mods, block, fails, cd, comp, rev in blocks:
        md += [block]
        if comp:
            md += [f"### Competitor table — {loc['label']}", "",
                   "| Query | Rank | Name | Rating | Reviews | Categories |",
                   "|---|---|---|---|---|---|"]
            for q, rows in comp.items():
                for r in rows:
                    cats = ", ".join(x for x in (r.get("categories") or []) if x)
                    md.append(f"| {q} | {r['rank']} | {r['name']} | {r.get('rating') or '—'} | "
                              f"{r.get('reviews') or 0} | {cats} |")
            md.append("")
        if rev:
            md += [f"**Reviews — {loc['label']}**: {rev.get('rating')} rating · "
                   f"{rev.get('count')} reviews · "
                   f"~{rev.get('per_month') if rev.get('per_month') is not None else 'n/a'} new/month "
                   f"(from returned reviews) · themes: "
                   f"{', '.join(rev.get('themes') or []) or 'n/a'}", ""]
        md += ["---", ""]

    md += ["## Files", "",
           f"- Snapshot: `{os.path.join(outdir, 'snapshot.json')}`", ""]

    with open(os.path.join(outdir, "report.md"), "w") as f:
        f.write("\n".join(md))
    with open(os.path.join(outdir, "snapshot.json"), "w") as f:
        json.dump(snapshot, f, indent=2)
    print("\n".join(md))


if __name__ == "__main__":
    sys.exit(main())
