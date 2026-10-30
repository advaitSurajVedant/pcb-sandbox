import json
import sys

arm = sys.argv[1]
d = "runs/builder/e246/%s1/" % arm
plan = json.load(open(d + "plan/plan.json"))["bundles"]
byn = {nm: w for w in plan for nm in w["nets"]}
rows = json.load(open("runs/builder/e247/clash_%s.json" % arm))["rows"]
for net, bun, onm, lay, hx, hy, kind in rows[:40]:
    a, b = byn[net], byn[onm]
    if a["bundle"] == b["bundle"]:
        print(net, onm, lay, hx, hy, "bundle", bun, "lane_idx", a.get("lane_idx"), b.get("lane_idx"))
        for w in (a, b):
            print("  ", len(w["dpts"]), [[round(v, 2) for v in p] for p in w["dpts"]][:12])
        break
