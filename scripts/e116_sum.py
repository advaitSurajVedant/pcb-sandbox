import json, collections
R = json.load(open("/home/advait/pcb-sandbox/runs/builder/e116/flood.json"))
for g in ("fail", "control"):
    rs = [r for r in R.values() if r["group"] == g]
    print(g, len(rs), "laid", sum(r["laid"] for r in rs))
    for ly in ("F.Cu", "B.Cu"):
        L = [r["layers"][ly] for r in rs if ly in r["layers"]]
        if not L: continue
        for s in "ab":
            cells = sorted(x[s]["cells"] for x in L)
            b = collections.Counter()
            for x in L: b.update(x[s]["boundary"])
            print(" ", ly, s, "n", len(L), "cells min/med/max", cells[0], cells[len(cells)//2], cells[-1], "meets", sum(x[s]["meets_goal"] for x in L),
                  "capped", sum(x[s]["capped"] for x in L), "start_ok", sum(x[s]["start_ok"] for x in L), "bnd", dict(b))
        print("  step", L[0]["step"], "w", L[0]["w"], "c", L[0]["c"], "cp", L[0]["cp"], "dist", sorted(set(x["pad_dist_mm"] for x in L))[:3], "closest_a", sorted(x["a"]["closest_mm"] for x in L)[:3])
