# gmb-daily-audit
When:  daily, once GOOGLE_MAPS_API_KEY is set — "check the Google Business Profile"
Steps:
 1. Confirm GOOGLE_MAPS_API_KEY is present; if not, stop and report "Not checked — key missing".
 2. Query Places API (New) searchText for each studio (name + address from locations.json).
 3. Compare NAP with locations.json; check categories, hours, photos, rating, review count.
 4. Write jobs/gmb-audit/reports/<date>/report.md + snapshot.json.
 5. Log the run with scripts/log_run.py and push.
Never: post, reply or edit the profile; estimate missing data.
Proof: report.md + snapshot.json opened; every NAP mismatch has both values.
