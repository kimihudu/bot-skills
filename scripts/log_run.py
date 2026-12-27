# python3 scripts/log_run.py BOT TASK done|failed|needs_approval PROOF
import datetime, json, pathlib, sys
if len(sys.argv) != 5 or sys.argv[3] not in ("done", "failed", "needs_approval"):
    sys.exit("usage: log_run.py BOT TASK done|failed|needs_approval PROOF")
bot, task, result, proof = sys.argv[1:]
if result == "done" and not proof.strip():
    sys.exit("done needs proof")
row = dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           bot=bot, task=task, result=result, proof=proof)
with (pathlib.Path(__file__).resolve().parent.parent / "runs.jsonl").open("a") as f:
    f.write(json.dumps(row) + "\n")
