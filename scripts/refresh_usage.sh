#!/usr/bin/env bash
# Refresh usage.json from the Hermes state DB and push it to the repo when it changed.
# Installed in the user crontab (every 15 min) so the graph header stays current.
set -euo pipefail
cd /home/hermes/bot-skills
python3 scripts/token_cost_report.py --out usage.json >/dev/null
if git diff --quiet -- usage.json; then
  exit 0
fi
git add usage.json
git -c user.name="Hermes" -c user.email="hermes@nousresearch.local" \
    commit -m "Refresh token usage $(date -u +%Y-%m-%dT%H:%MZ)" >/dev/null
git pull --rebase -q origin main || true
git push -q || true
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) usage.json pushed"
