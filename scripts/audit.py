import csv, pathlib
f = pathlib.Path(__file__).resolve().parent.parent / "routines.csv"
for r in csv.DictReader(f.open()):
    n = float(r["runs_per_day"]); tips = []
    if r["read_by_someone"] == "no": tips = ["suggest cutting it"]
    else:
        if r["has_event"] == "yes": tips.append("wake on a filtered event")
        elif n > 24: tips.append("slow to hourly or less")
        if r["long_chat"] == "yes": tips.append("move to a fresh bot")
        if r["fixed_steps"] == "yes": tips.append("turn steps into a script")
    print(f'{r["name"]} ({n:g}/day): {"; ".join(tips) or "fine"}')
