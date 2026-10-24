"""/usr/bin/python3 scripts/e069_run.py <board-substr> <run> [window=1]  (hard stop = 600 - runtime - 10 s)"""
import json
import re
import sys

sys.path.insert(0, ".")
from pathlib import Path  # noqa: E402

from router.bundle_finish.finish import finish  # noqa: E402

raw = json.load(open("runs/builder/e066/part0_raw.json"))
run = int(sys.argv[2])
w = (sys.argv[3] if len(sys.argv) > 3 else "1") == "1"
row = [r for r in raw if sys.argv[1] in r["board"] and r["run"] == run][0]
src = Path(re.sub(r"/runs/wt/e11-v40-r\d+/", "/", row["routed"]))
left = 600 - row["runtime"] - 10
out = Path("runs/builder/e069") / f"{row['board'][:20]}_r{run}_w{int(w)}"
out.parent.mkdir(parents=True, exist_ok=True)
lg = open("runs/builder/e069/log.txt", "a")
res = finish(src, out.with_suffix(".kicad_pcb"), left, lambda d: print(row["board"][:8], run, json.dumps(d), file=lg), window=w)
res["drc_before"] = sum(res["drc_before"].values())
res["drc_after"] = sum(res["drc_after"].values())
print(row["board"][:14], "run", run, "left", round(left, 1), json.dumps(res))
