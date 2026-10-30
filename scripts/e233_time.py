import json, glob, sys
sys.path.insert(0, ".")
from eval import budget
rows = []
for f in sorted(glob.glob("runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__*.json")):
    d = json.load(open(f))
    if d.get("clean") or "classes" not in d:
        continue
    bid = f.split("/")[-1][:-5]
    b = budget.for_board("dev-v2-rs2", bid)
    bud = b.get("route_s") or b.get("route")
    rt = d["runtime_s"]
    left = bud - rt
    rows.append(dict(board=bid.replace("pcbench__", ""), opens=d["opens"], via_opens=d["classes"]["via"], v40_runtime_s=round(rt), budget_s=bud,
                     left_s=round(left), reroute_needs_s=round(rt), fits=left >= rt, fits_half=left >= rt / 2))
json.dump(rows, open("runs/builder/e233/time.json", "w"), indent=1)
for r in rows: print(r)
