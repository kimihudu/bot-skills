# Clarity report (daily)

Job request: [REQUEST.md](REQUEST.md) · Skill: [SKILL.md](SKILL.md)

Pulls Microsoft Clarity Data Export API data (last 1–3 days) and writes:
traffic, pages with dead/rage clicks, low-traffic pages, scroll depth (heatmap proxy).

## Run

```bash
python3 clarity.py --out reports --days 1
python3 clarity.py --fixture sample-live-insights.json --out /tmp/out   # offline test
```

## Env

- `CLARITY_API_TOKEN` — Clarity → Settings → Data Export → Generate new API token.
  Read from the environment or `~/.hermes/.env` (or `--env-file PATH`).
- No token currently configured: the report says **Not checked — CLARITY_API_TOKEN is not set**.

## Limits

- API returns 1–3 days only (last 24/48/72 h), max 10 calls/day/project, 1000 rows.
- Heatmap images are not in the API; the report links to the Clarity UI and uses scroll depth,
  dead clicks and rage clicks as proxies.
- `sample-live-insights.json` is a synthetic fixture for offline testing, not real data.
