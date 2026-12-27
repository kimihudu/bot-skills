# Product audit (daily) — pricing + product info

Job request: [REQUEST.md](REQUEST.md) · Skill: [SKILL.md](SKILL.md)

## Run

```bash
python3 audit.py --config locations.json --out reports --html-cache /path/to/cache
```

- `locations.json` here is a copy of the studio config (or pass `../aeo-gbp-grader/locations.json`).
- Without `--html-cache` the script fetches live (blocked by 429 from this server today).
- Report: `reports/<date>/report.md` + `snapshot.json`. Diffs prices against the previous snapshot.

## Last run — 2026-12-27
See `reports/2026-12-27/report.md`.

## Needs the cache
Product pages are captured by browser because direct HTTP gets the Vercel 429 checkpoint.
