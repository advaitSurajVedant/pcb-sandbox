"""pcb-rrra: summary of runs/builder/pcb-rrra/free_space.json (informational). Prints one JSON line."""
import json
import statistics as st
import sys
from pathlib import Path

import numpy as np


def spearman(a, b):
    ra = np.argsort(np.argsort(a, kind="stable"), kind="stable")
    rb = np.argsort(np.argsort(b, kind="stable"), kind="stable")
    return float(np.corrcoef(ra, rb)[0, 1])


d = json.load(open(Path(__file__).resolve().parents[1] / "runs/builder/pcb-rrra/free_space.json"))
N = len(d)
out = {"boards": N}
for key in ("regions", "usable_regions", "sliver_share"):
    more, ratios, spread_gt = 0, [], 0
    for b, v in d.items():
        des = v["designer"][key]
        rs = [r[key] for r in v["runs"]]
        m = st.mean(rs)
        more += m > des
        if des:
            ratios.append(m / des)
        spread_gt += (max(rs) - min(rs)) > abs(m - des)
    out[key] = {"ours_more": more, "median_ratio": round(st.median(ratios), 3), "spread_gt_gap": spread_gt}
dr = [st.mean(r["regions"] for r in v["runs"]) - v["designer"]["regions"] for v in d.values()]
dw = [st.mean(r["wasted_mm2"] for r in v["runs"]) - v["designer"]["wasted_mm2"] for v in d.values()]
out["spearman_regions_vs_wasted"] = round(spearman(dr, dw), 3)
out["opposite_sign"] = sum(1 for a, b in zip(dr, dw) if a * b < 0)
secs = [v["seconds"] for v in d.values()]
out["seconds"] = {"max": max(secs), "median": st.median(secs)}
out["outline_box_fallbacks"] = sum(v["designer"]["outline"] != "edge_cuts" for v in d.values())
print(json.dumps(out))
