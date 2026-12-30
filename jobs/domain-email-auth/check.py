#!/usr/bin/env python3
"""Domain email authentication check — SPF, DKIM, DMARC, MX via DNS-over-HTTPS.

Read-only: queries public DNS (Google DoH, Cloudflare fallback) only.
No credentials, no mailbox access, no sending.

Usage:
  python3 jobs/domain-email-auth/check.py \
      --config jobs/domain-email-auth/config.json \
      --out jobs/domain-email-auth/reports
"""
from __future__ import annotations

import argparse
import base64
import datetime
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request

DOH = ("https://dns.google/resolve", "https://cloudflare-dns.com/dns-query")
UA = "hh-email-auth-check/1.0 (+bot-skills)"
MANUAL_CHECKS = (
    ("Google Admin Toolbox CheckMX", "https://toolbox.googleapps.com/apps/checkmx/"),
    ("MXToolbox SuperTool (spf:, dkim::google, dmarc:, blacklist)", "https://mxtoolbox.com/SuperTool.aspx"),
    ("Gmail 'Show original' — SPF/DKIM/DMARC PASS on a live test send", "https://mail.google.com/"),
    ("Mail-Tester score 9+/10", "https://www.mail-tester.com/"),
    ("Google Postmaster Tools (reputation + spam rate)", "https://postmaster.google.com/"),
)


# ---------------------------------------------------------------- DoH helpers

def doh(name: str, rtype: str):
    """Return (parsed_json, None) or (None, error_string)."""
    last = None
    for base in DOH:
        url = base + "?" + urllib.parse.urlencode({"name": name, "type": rtype})
        req = urllib.request.Request(url, headers={"Accept": "application/dns-json", "User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return json.load(r), None
        except Exception as e:  # noqa: BLE001
            last = f"{base}: {e}"
    return None, last


def unquote_txt(data: str) -> str:
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', data)
    if parts:
        return "".join(p.replace('\\"', '"').replace("\\\\", "\\") for p in parts)
    return data.strip()


def txt_lookup(name: str):
    d, err = doh(name, "TXT")
    if err:
        return [], err
    return [unquote_txt(a.get("data", "")) for a in (d.get("Answer") or []) if a.get("type") == 16], None


def tags(record: str) -> dict:
    out = {}
    for part in record.split(";"):
        part = part.strip()
        if not part or "=" not in part:
            continue
        k, v = part.split("=", 1)
        out[k.strip().lower()] = v.strip()
    return out


# ---------------------------------------------------------------- SPF

def check_spf(domain: str, cfg: dict) -> dict:
    txts, err = txt_lookup(domain)
    if err:
        return {"status": "not_checked", "error": err, "score": 0, "max": 30}
    spf = [t for t in txts if t.strip().lower().startswith("v=spf1")]
    res = {"count": len(spf), "records": spf, "txt_count": len(txts)}
    if not spf:
        res.update(status="fail", verdict="No SPF record", qualifier=None, lookups=None,
                   includes=[], ip4=[], score=0, max=30,
                   action="Publish one SPF TXT record (v=spf1 ... include:_spf.google.com ~all)")
        return res
    if len(spf) > 1:
        res.update(status="fail", verdict=f"{len(spf)} SPF records — duplicates break SPF",
                   qualifier=None, lookups=None, includes=[], ip4=[],
                   score=0, max=30,
                   action="Delete all but one SPF TXT record (WPX: add-only panel → ask WPX support to remove the extra)")
        return res

    rec = spf[0].strip()
    tokens = rec.split()[1:]
    qualifier, mechanisms = None, []
    lookups = 0
    includes, ip4, ip6 = [], [], []
    for tok in tokens:
        low = tok.lower()
        m = re.fullmatch(r"([+\-~?])?all", low)
        if m:
            qualifier = (m.group(1) or "+") + "all"
            continue
        mechanisms.append(tok)
        base = low.split(":", 1)[0].split("/", 1)[0]
        if base in ("include", "a", "mx", "ptr", "exists") or low.startswith("redirect="):
            lookups += 1
        if low.startswith("include:"):
            includes.append(tok.split(":", 1)[1])
        elif low.startswith("ip4:"):
            ip4.append(tok.split(":", 1)[1])
        elif low.startswith("ip6:"):
            ip6.append(tok.split(":", 1)[1])

    required = [x.lower() for x in cfg.get("spf_required_includes", [])]
    missing = [x for x in required if x not in [i.lower() for i in includes]]

    score = 10  # exactly one record
    notes = []
    if qualifier in ("~all", "-all"):
        score += 10
        q_status = "pass"
    elif qualifier == "?all":
        score += 4
        q_status = "warn"
        notes.append("SPF ends in ?all (neutral) — change to ~all (softfail) once Google Workspace sending is confirmed")
    elif qualifier == "+all":
        q_status = "fail"
        notes.append("SPF ends in +all — anyone can send as this domain; change to ~all immediately")
    else:
        q_status = "fail"
        notes.append("SPF has no 'all' mechanism — add ~all")

    inc_ok = not missing
    if inc_ok:
        score += 5
    else:
        notes.append("Missing required include(s): " + ", ".join(missing))

    lookup_ok = lookups <= 10
    if lookup_ok:
        score += 5
    else:
        notes.append(f"SPF uses {lookups} DNS lookups (>10 limit) — sending will permerror")

    status = "pass" if (q_status == "pass" and inc_ok and lookup_ok) else ("warn" if q_status != "fail" else "fail")
    res.update(status=status, verdict=f"one record, ends in {qualifier or '(none)'}", qualifier=qualifier,
               mechanisms=mechanisms, lookups=lookups, lookup_limit_ok=lookup_ok,
               includes=includes, ip4=ip4, ip6=ip6, missing_includes=missing,
               notes=notes, score=score, max=30,
               action="; ".join(notes) if notes else "Keep exactly one SPF record")
    return res


# ---------------------------------------------------------------- DKIM

def key_bits(p: str):
    try:
        raw = base64.b64decode(p + "=" * (-len(p) % 4))
    except Exception:  # noqa: BLE001
        return None
    n = len(raw)
    if n >= 500:
        return 4096
    if n >= 250:
        return 2048
    if n >= 120:
        return 1024
    return None


def check_dkim(domain: str, cfg: dict) -> dict:
    selectors = cfg.get("dkim_selectors", ["google"])
    found = []
    errors = []
    for sel in selectors:
        name = f"{sel}._domainkey.{domain}"
        txts, err = txt_lookup(name)
        if err:
            errors.append(f"{name}: {err}")
            continue
        recs = [t for t in txts if "DKIM1" in t or "p=" in t]
        if not recs:
            continue
        rec = recs[0].strip()
        t = tags(rec)
        p = t.get("p", "")
        bits = key_bits(p) if p else None
        found.append({
            "selector": sel, "name": name, "record": rec, "version": t.get("v"),
            "key_type": t.get("k", "rsa"), "bits": bits, "p_len": len(p),
            "revoked": p == "", "valid": p != "" and (bits or 0) >= 1024,
        })
    if not found:
        return {"status": "fail", "found": False, "selectors_checked": selectors, "errors": errors,
                "score": 0, "max": 30, "verdict": "No DKIM TXT record for checked selectors",
                "action": f"Google Admin → Apps → Gmail → Authenticate email → generate 2048-bit key "
                          f"(selector {selectors[0]}), add TXT at WPX, then click Start authentication"}
    best = sorted(found, key=lambda x: -(x["bits"] or 0))[0]
    if not best["valid"]:
        status, score = "fail", 0
        verdict = "DKIM record present but key is revoked/invalid"
        action = "Regenerate the DKIM key in Google Admin and replace the TXT record"
    elif (best["bits"] or 0) >= 2048:
        status, score = "pass", 30
        verdict = f"DKIM present ({best['selector']}, {best['bits']}-bit RSA)"
        action = "DNS record is in place. Manual: confirm Google Admin shows DKIM active, then Send test"
    else:
        status, score = "warn", 15
        verdict = f"DKIM present but only {best['bits'] or '?'}-bit RSA — prefer 2048-bit"
        action = "Rotate to a 2048-bit key in Google Admin"
    return {"status": status, "found": True, "selectors_checked": selectors, "selectors_found": found,
            "selector": best["selector"], "bits": best["bits"], "key_type": best["key_type"],
            "score": score, "max": 30, "verdict": verdict, "action": action, "errors": errors}


# ---------------------------------------------------------------- DMARC

def check_dmarc(domain: str, cfg: dict) -> dict:
    txts, err = txt_lookup(f"_dmarc.{domain}")
    if err:
        return {"status": "not_checked", "error": err, "score": 0, "max": 25}
    recs = [t for t in txts if t.strip().lower().startswith("v=dmarc1")]
    res = {"count": len(recs), "records": recs}
    if not recs:
        res.update(status="fail", policy=None, rua=None, pct=None, score=0, max=25,
                   verdict="No DMARC record",
                   action="Add TXT _dmarc with at least v=DMARC1; p=none; rua=mailto:dmarc@domain")
        return res
    if len(recs) > 1:
        res.update(status="fail", policy=None, rua=None, pct=None, score=0, max=25,
                   verdict=f"{len(recs)} DMARC records — more than one is treated as no DMARC",
                   action="Leave exactly one _dmarc TXT record")
        return res

    rec = recs[0].strip()
    t = tags(rec)
    policy = (t.get("p") or "").lower()
    rua = t.get("rua")
    pct = t.get("pct")
    score = 10  # present and parseable
    notes = []
    if policy == "reject":
        score += 10
        p_score = "pass"
    elif policy == "quarantine":
        score += 8
        p_score = "pass"
    elif policy == "none":
        score += 4
        p_score = "warn"
        notes.append("p=none — monitoring only; move to p=quarantine after 2–4 weeks of clean reports")
    else:
        p_score = "fail"
        notes.append(f"Unknown/missing DMARC policy p={policy or '(missing)'}")
    if rua:
        score += 5
    else:
        notes.append("No rua= reporting address — add rua=mailto:dmarc@… to receive aggregate reports")
    status = "pass" if p_score == "pass" and rua else "warn"
    if p_score == "fail":
        status = "fail"
    res.update(status=status, record=rec, policy=policy or None, sp=t.get("sp"), pct=pct, rua=rua,
               rua_present=bool(rua), score=score, max=25,
               verdict=f"v=DMARC1; p={policy or '?'}" + ("" if rua else " (no rua)"),
               action="; ".join(notes) if notes else "None — keep monitoring reports")
    return res


# ---------------------------------------------------------------- MX

def check_mx(domain: str, cfg: dict) -> dict:
    d, err = doh(domain, "MX")
    if err:
        return {"status": "not_checked", "error": err, "score": 0, "max": 15}
    mx = []
    for a in (d.get("Answer") or []):
        if a.get("type") == 15:
            parts = a.get("data", "").split()
            if len(parts) == 2:
                mx.append({"priority": int(parts[0]), "host": parts[1].rstrip(".").lower()})
    mx.sort(key=lambda x: x["priority"])
    expected = [h.lower().rstrip(".") for h in cfg.get("mx_expected", [])]
    res = {"records": mx, "count": len(mx), "expected": expected}
    if not mx:
        res.update(status="fail", verdict="No MX records — domain cannot receive email",
                   score=0, max=15, action="Restore MX (Google Workspace: 1 smtp.google.com)")
        return res
    if mx[0]["host"] == "":
        res.update(status="warn", verdict="Null MX (.) — domain explicitly accepts no mail", score=0, max=15,
                   action="Remove the null MX if this domain should receive email")
        return res
    matched = [r for r in mx if r["host"] in expected] if expected else mx
    score = 0
    if matched:
        score += 10
    if len(mx) == 1:
        score += 5
    elif len(mx) > 1:
        score += 3
    status = "pass" if (matched and score >= 13) else ("warn" if matched else "warn")
    if not matched:
        verdict = f"MX present but does not match expected {expected}"
    else:
        verdict = "MX " + ", ".join(f"{r['priority']} {r['host']}" for r in mx)
    res.update(status=status, matched=[r["host"] for r in matched], score=score, max=15,
               verdict=verdict,
               action="None" if matched else f"Point MX to {', '.join(expected) or 'the mail host'}")
    return res


# ---------------------------------------------------------------- DNSBL (light)

def check_dbl(domain: str) -> dict:
    q = f"{domain}.dbl.spamhaus.org"
    d, err = doh(q, "A")
    if err:
        return {"status": "not_checked", "detail": f"DNSBL query failed: {err}"}
    st = d.get("Status")
    ans = [a.get("data") for a in (d.get("Answer") or []) if a.get("type") == 1]
    if st == 3 or not ans:
        return {"status": "clean", "detail": "NXDOMAIN — domain not listed in Spamhaus DBL"}
    if any(x.startswith("127.0.1.") for x in ans):
        return {"status": "listed", "detail": f"Listed in Spamhaus DBL: {ans}"}
    if any(x.startswith("127.255.255.") for x in ans):
        return {"status": "not_checked", "detail": "DNSBL test blocked for public resolvers — use MXToolbox blacklist check"}
    return {"status": "listed" if ans else "clean", "detail": str(ans)}


# ---------------------------------------------------------------- report

STATUS_ICON = {"pass": "PASS", "warn": "WARN", "fail": "FAIL", "not_checked": "NOT CHECKED"}


def fmt_txt(rec: str, width: int = 110) -> str:
    return "`" + rec + "`"


def cell(s: str) -> str:
    return (s or "").replace("|", "\\|").replace("\n", " ")


def build_report(snap: dict, diff: list) -> str:
    c = snap["components"]
    checks = snap["checks"]
    L = []
    A = L.append
    A(f"# Domain email authentication — {snap['domain']}")
    A("")
    A(f"Run: {snap['date']} (UTC) · method: DNS-over-HTTPS (`dns.google`, Cloudflare fallback) · "
      f"read-only, no mailbox access")
    A("")
    A(f"## Score: {snap['score']}/100")
    A("")
    A(f"SPF {c['spf']}/30 · DKIM {c['dkim']}/30 · DMARC {c['dmarc']}/25 · MX {c['mx']}/15")
    A("")
    A("## Current findings")
    A("")
    A("| Record | Current value | Status | Action needed |")
    A("|---|---|---|---|")
    spf = checks["spf"]
    spf_val = spf["records"][0] if spf.get("records") else "—"
    A(f"| SPF | {cell(spf_val)} | {STATUS_ICON[spf['status']]} — {cell(spf.get('verdict',''))} | {cell(spf.get('action',''))} |")
    dk = checks["dkim"]
    if dk.get("found"):
        k = next((x for x in dk["selectors_found"] if x["selector"] == dk["selector"]), None)
        dk_val = f"{k['name']} present" if k else "present"
        if k:
            dk_val += f" ({k['bits'] or '?'}-bit {k['key_type']})"
    else:
        dk_val = "no record found"
    A(f"| DKIM | {cell(dk_val)} | {STATUS_ICON[dk['status']]} — {cell(dk.get('verdict',''))} | {cell(dk.get('action',''))} |")
    dm = checks["dmarc"]
    dm_val = dm["record"] if dm.get("record") else ("multiple" if dm.get("count", 0) > 1 else "no record found")
    A(f"| DMARC (`_dmarc`) | {cell(dm_val)} | {STATUS_ICON[dm['status']]} — {cell(dm.get('verdict',''))} | {cell(dm.get('action',''))} |")
    mx = checks["mx"]
    mx_val = ", ".join(f"{r['priority']} {r['host']}" for r in mx.get("records", [])) or "no record found"
    A(f"| MX | {cell(mx_val)} | {STATUS_ICON[mx['status']]} — {cell(mx.get('verdict',''))} | {cell(mx.get('action',''))} |")
    A("")
    if snap.get("notes"):
        A("**Access / DNS notes**")
        for n in snap["notes"]:
            A(f"- {n}")
        A("")
    A("## Details")
    A("")
    A("### SPF")
    A("")
    if spf.get("records"):
        for r in spf["records"]:
            A(f"- `{r}`")
    A(f"- SPF records found: **{spf.get('count', 0)}** (must be exactly 1) · TXT records on apex: {spf.get('txt_count', '?')}")
    if spf.get("lookups") is not None:
        A(f"- DNS lookups: {spf['lookups']} of 10 · mechanisms: {', '.join(spf.get('mechanisms', [])) or '—'}")
        A(f"- Qualifier: **{spf.get('qualifier') or '(none)'}** · includes: {', '.join(spf.get('includes', [])) or '—'}")
        A(f"- ip4 senders: {', '.join(spf.get('ip4', [])) or '—'} · ip6: {', '.join(spf.get('ip6', [])) or '—'}")
    for n in spf.get("notes", []):
        A(f"- ⚠ {n}")
    A("")
    A("### DKIM")
    A("")
    A(f"- Selectors checked: {', '.join(dk.get('selectors_checked', []))}")
    for s in dk.get("selectors_found", []):
        A(f"- {s['name']}: {s['bits'] or '?'}-bit {s['key_type']} · valid: {s['valid']}")
    if dk.get("errors"):
        A(f"- Lookup errors: {', '.join(dk['errors'])}")
    A("- Google Admin activation state: **not checked** (requires Workspace Admin login — Jass)")
    A("")
    A("### DMARC")
    A("")
    if dm.get("record"):
        A(f"- `{dm['record']}`")
    A(f"- Policy: **p={dm.get('policy')}** · sp={dm.get('sp') or '—'} · pct={dm.get('pct') or '100 (default)'} · "
      f"rua={dm.get('rua') or 'none'}")
    A("")
    A("### MX")
    A("")
    if mx.get("records"):
        for r in mx["records"]:
            A(f"- {r['priority']} {r['host']}")
    else:
        A("- no MX records")
    A(f"- Expected: {', '.join(mx.get('expected', [])) or '—'}")
    A("")
    A("### Domain blacklist (light check)")
    A("")
    dbl = snap.get("dbl", {})
    A(f"- Spamhaus DBL: **{dbl.get('status', 'not_checked')}** — {dbl.get('detail', '')}")
    A("- Full multi-blocklist scan: **not checked** by script — run MXToolbox blacklist check (manual)")
    A("")
    A("## Phase 1 — domain authentication tasks")
    A("")
    A("| Task | Owner | Script-verified status | Acceptance criteria |")
    A("|---|---|---|---|")
    dk_ok = dk["status"] == "pass"
    A(f"| 1.1 Add DKIM | Jass (Workspace Admin) + WPX | {'DNS record present' if dk_ok else STATUS_ICON[dk['status']]} | TXT google._domainkey resolves publicly and Google Admin shows DKIM active (Google Admin part = manual) |")
    spf_ok = spf["status"] == "pass"
    A(f"| 1.2 Fix SPF | Jass / IT (WPX) | {STATUS_ICON[spf['status']]} — {cell(spf.get('verdict',''))} | Exactly ONE SPF TXT record ending in ~all |")
    A(f"| 1.3 Review DMARC | Jass / Mochi | {STATUS_ICON[dm['status']]} — {cell(dm.get('verdict',''))} | v=DMARC1; p=none; valid at launch; follow-up logged for rua + p=quarantine |")
    A("")
    A("## Phase 2 — sending mailbox vs mailing tool (decision, not a DNS check)")
    A("")
    A("- **Option A — new Workspace user (e.g. news@):** familiar Gmail, isolates admin@; costs an extra seat; manual unsubscribes; Google sending limits apply.")
    A("- **Option B — Mailchimp / Brevo free tier:** automatic unsubscribes, bounce tracking, individual sends; needs initial tool + DNS setup.")
    A("- Both share the domain reputation of happyhandspottery.ca — clean lists, gradual warm-up, low complaints.")
    A("")
    A("## Phase 3 — verification checks (manual — NOT checked by this script)")
    A("")
    for name, url in MANUAL_CHECKS:
        A(f"- ☐ {name} — {url}")
    A("")
    A("Script can only confirm the DNS records. Deliverability PASS results (Gmail Show original, Mail-Tester, "
      "Postmaster Tools) must be captured from a real test send before launch.")
    A("")
    A("## Acceptance criteria")
    A("")
    A("| Criterion | Status |")
    A("|---|---|")
    A(f"| SPF PASS | {'yes' if spf['status'] == 'pass' else STATUS_ICON[spf['status']]} |")
    A(f"| DKIM PASS (DNS record) | {'yes' if dk['status'] == 'pass' else STATUS_ICON[dk['status']]} |")
    A(f"| DMARC valid record | {'yes — p=none (monitor mode)' if dm['status'] == 'warn' else ('yes' if dm['status'] == 'pass' else STATUS_ICON[dm['status']])} |")
    A(f"| Exactly one SPF record | {'yes' if spf.get('count') == 1 else 'no'} |")
    A(f"| MX healthy | {'yes' if mx['status'] == 'pass' else STATUS_ICON[mx['status']]} |")
    A(f"| Zero blacklist listings | {'Spamhaus DBL clean only — full check manual' if dbl.get('status') == 'clean' else (dbl.get('status') or 'not checked')} |")
    A("| Mail-Tester 9+/10 | not checked — manual |")
    A("")
    A("## Change since previous run")
    A("")
    if diff:
        for d in diff:
            A(f"- {d}")
    elif not snap.get("prev_date"):
        A("- First run — no previous snapshot to compare against.")
    else:
        A(f"- No change since {snap['prev_date']} snapshot.")
    A("")
    A("## Notes & limits")
    A("")
    A("- Read-only: DNS-over-HTTPS only. No mailbox, no Google Admin, no sending.")
    A("- DNS answers can be cached by the resolvers (TTL shown in snapshot.json); wait for TTL before re-checking a change.")
    A("- WPX DNS panel allows adding records only — to change SPF, add the new record then have WPX support delete the old one (never leave two SPF records).")
    A("- admin@happyhandspottery.ca has no Google Workspace Admin rights — Jass completes the Workspace Admin steps.")
    A("")
    return "\n".join(L) + "\n"


def compare(prev: dict, cur: dict) -> list:
    out = []
    def add(label, a, b):
        if a != b:
            out.append(f"{label}: {a} → {b}")
    if prev.get("score") != cur.get("score"):
        out.append(f"score: {prev.get('score')} → {cur.get('score')}")
    p, c = prev.get("checks", {}), cur.get("checks", {})
    add("SPF record count", p.get("spf", {}).get("count"), c.get("spf", {}).get("count"))
    add("SPF qualifier", p.get("spf", {}).get("qualifier"), c.get("spf", {}).get("qualifier"))
    add("SPF lookups", p.get("spf", {}).get("lookups"), c.get("spf", {}).get("lookups"))
    add("SPF record", (p.get("spf", {}).get("records") or [None])[0], (c.get("spf", {}).get("records") or [None])[0])
    add("DKIM found", p.get("dkim", {}).get("found"), c.get("dkim", {}).get("found"))
    add("DKIM bits", p.get("dkim", {}).get("bits"), c.get("dkim", {}).get("bits"))
    add("DKIM selector", p.get("dkim", {}).get("selector"), c.get("dkim", {}).get("selector"))
    add("DMARC record", p.get("dmarc", {}).get("record"), c.get("dmarc", {}).get("record"))
    add("DMARC rua", p.get("dmarc", {}).get("rua"), c.get("dmarc", {}).get("rua"))
    add("MX", ", ".join(f"{r['priority']} {r['host']}" for r in p.get("mx", {}).get("records", [])) or None,
        ", ".join(f"{r['priority']} {r['host']}" for r in c.get("mx", {}).get("records", [])) or None)
    add("Spamhaus DBL", prev.get("dbl", {}).get("status"), cur.get("dbl", {}).get("status"))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Check SPF/DKIM/DMARC/MX for one or more domains")
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True, help="reports directory")
    ap.add_argument("--domain", help="override the domain to check")
    ap.add_argument("--date", help="report date (YYYY-MM-DD), default today UTC")
    args = ap.parse_args()

    cfg_all = json.loads(pathlib.Path(args.config).read_text())
    domains = cfg_all.get("domains", [])
    if args.domain:
        domains = [d for d in domains if d.get("domain") == args.domain] or [{"domain": args.domain}]
    if not domains:
        print("no domains in config", file=sys.stderr)
        return 2

    today = args.date or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    outdir = pathlib.Path(args.out)
    prevs = sorted(outdir.glob("*/snapshot.json"))

    for cfg in domains:
        domain = cfg["domain"]
        spf = check_spf(domain, cfg)
        dkim = check_dkim(domain, cfg)
        dmarc = check_dmarc(domain, cfg)
        mx = check_mx(domain, cfg)
        dbl = check_dbl(domain)
        score = sum(x.get("score", 0) for x in (spf, dkim, dmarc, mx))
        snap = {
            "date": today,
            "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "domain": domain,
            "score": score,
            "components": {"spf": spf["score"], "dkim": dkim["score"], "dmarc": dmarc["score"], "mx": mx["score"]},
            "checks": {"spf": spf, "dkim": dkim, "dmarc": dmarc, "mx": mx},
            "dbl": dbl,
            "notes": cfg.get("notes", []),
            "manual_checks": [{"name": n, "url": u, "status": "not_checked"} for n, u in MANUAL_CHECKS],
        }
        prev = None
        for p in reversed(prevs):
            if p.parent.name < today:
                try:
                    prev = json.loads(p.read_text())
                    break
                except Exception:  # noqa: BLE001
                    continue
        diff = compare(prev, snap) if prev else []
        snap["prev_date"] = (prev or {}).get("date")
        snap["diff"] = diff

        daydir = outdir / today
        daydir.mkdir(parents=True, exist_ok=True)
        (daydir / "snapshot.json").write_text(json.dumps(snap, indent=2))
        report = build_report(snap, diff)
        (daydir / "report.md").write_text(report)
        label = cfg.get("label", domain)
        print(f"{label} ({domain}): score {score}/100 — SPF {spf['status']} ({spf['score']}/{spf['max']}), "
              f"DKIM {dkim['status']} ({dkim['score']}/{dkim['max']}), DMARC {dmarc['status']} ({dmarc['score']}/{dmarc['max']}), "
              f"MX {mx['status']} ({mx['score']}/{mx['max']}), DBL {dbl['status']}")
        print(f"report: {daydir / 'report.md'}")
        print(f"snapshot: {daydir / 'snapshot.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
