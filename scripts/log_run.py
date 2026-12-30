# python3 scripts/log_run.py BOT TASK done|failed|needs_approval PROOF
import datetime, json, pathlib, subprocess, sys
if len(sys.argv) != 5 or sys.argv[3] not in ("done", "failed", "needs_approval"):
    sys.exit("usage: log_run.py BOT TASK done|failed|needs_approval PROOF")
bot, task, result, proof = sys.argv[1:5]
if result == "done" and not proof.strip():
    sys.exit("done needs proof")
row = dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           bot=bot, task=task, result=result, proof=proof)
here = pathlib.Path(__file__).resolve().parent
with (here.parent / "runs.jsonl").open("a") as f:
    f.write(json.dumps(row) + "\n")
# keep the job board in sync with the run log (so "Last run" is never stale)
subprocess.run([sys.executable, str(here / "build_index.py")], check=False)
