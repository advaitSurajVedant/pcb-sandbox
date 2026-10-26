import json, sys, glob
sys.path.insert(0, ".")
from eval import budget
j = json.load(open("runs/builder/e143/dsza_jobs.json"))
bs = [budget.for_board("dev-v2-rs2", "pcbench__" + x)["route_s"] for _, x in j]
print(len(j), sum(bs), max(bs), round((sum(bs) / 8 + max(bs)) / 60 + 15))
for a in ("via120", "combo"):
    for f in glob.glob(f"runs/e143/{a}/*ExG*/log.json"):
        print(a, json.dumps(json.load(open(f)).get("e143"))[:300])
