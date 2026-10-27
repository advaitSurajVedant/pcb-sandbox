import json, glob, subprocess, sys
sys.path.insert(0, ".")
from pathlib import Path
from eval import budget
import scripts.e167_data as E
d = {}
for f in sorted(glob.glob("runs/builder/e167/rows/*.sum.json")):
    s = json.load(open(f))
    n = Path(f).name[:-9]
    d[n] = dict((k, s.get(k)) for k in ("match", "labels", "budget_s", "cap_s", "used_budget_s", "route_s", "exit", "classes"))
    if "labels" not in s:
        d[n]["keys"] = list(s)
r = subprocess.run(["uv", "run", "python", "scripts/e167_data.py", "pick", "150", "100", "400"], capture_output=True, text=True)
pk = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else []
tot = 0
for n, c in pk:
    try:
        tot += int(budget.for_input(E.DATA / n / "unrouted.kicad_pcb")["route_s"])
    except Exception:
        pass
d["projection"] = dict(boards=len(pk), sum_budget_s=tot, hours_at_16_parallel_upper=round(tot / 16 / 3600, 2))
json.dump(d, open("runs/builder/e167/dry.json", "w"), indent=1)
print(json.dumps(d)[:2500])
