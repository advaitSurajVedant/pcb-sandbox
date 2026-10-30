"""E247: for each wire clash, min centre gap between the two planned lanes (same layer, sampled 0.05) and TIGHT. usage: e247_gap.py DE"""
import json
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, ".")
from router.core import spine  # noqa: E402

arm = sys.argv[1]
d = "runs/builder/e246/%s1/" % arm
plan = json.load(open(d + "plan/plan.json"))["bundles"]
byn = {}
for w in plan:
    for nm in w["nets"]:
        byn[nm] = w
rows = json.load(open("runs/builder/e247/clash_%s.json" % arm))["rows"]


def pts(dp, lay):
    out = []
    for u, v in zip(dp, dp[1:]):
        if u[:2] == v[:2] or int(u[2]) != lay:
            continue
        m = max(int(np.hypot(v[0] - u[0], v[1] - u[1]) / 0.05), 1)
        out += [(u[0] + (v[0] - u[0]) * q / m, u[1] + (v[1] - u[1]) * q / m) for q in range(m + 1)]
    return np.array(out)


res = []
for net, bun, onm, lay, hx, hy, kind in rows:
    a, b = byn.get(net), byn.get(onm)
    li = 0 if str(lay) in ("0", "F.Cu") else 1
    pa, pb = pts(a["dpts"], li), pts(b["dpts"], li)
    if len(pa) == 0 or len(pb) == 0:
        res.append((None, kind))
        continue
    dd, _ = cKDTree(pb).query(pa)
    res.append((round(float(dd.min()), 3), "same bus" if a["bundle"] == b["bundle"] else "other bus"))
print("TIGHT", spine.TIGHT)
print(sorted(res, key=lambda r: (r[1], r[0] or 9))[:30])
