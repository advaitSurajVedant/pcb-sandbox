"""/usr/bin/python3 scripts/e066_run.py <board-substr> <budget_s> [run]"""
import json
import re
import sys

sys.path.insert(0, ".")
from pathlib import Path  # noqa: E402

from router.bundle_finish.finish import finish  # noqa: E402

raw = json.load(open("runs/builder/e066/part0_raw.json"))
run = int(sys.argv[3]) if len(sys.argv) > 3 else 1
row = [r for r in raw if sys.argv[1] in r["board"] and r["run"] == run][0]
src = Path(re.sub(r"/runs/wt/e11-v40-r\d+/", "/", row["routed"]))
out = Path("runs/builder/e066") / row["board"][:30]
f = open("runs/builder/e066/moves.jsonl", "a")


def log(d):
    f.write(json.dumps(dict(board=row["board"][:20], run=run, **d)) + "\n")
    f.flush()


res = finish(src, out / "final.kicad_pcb", float(sys.argv[2]), log)
res["drc_before"] = sum(res["drc_before"].values())
res["drc_after"] = sum(res["drc_after"].values())
print(row["board"][:20], json.dumps(res))
