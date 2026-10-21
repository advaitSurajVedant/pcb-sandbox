"""pcb-bcw0 step 4 part 1: the opens of the stored routes with positions, gap and the nearest foreign copper."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, ".")
from eval import drc, metrics
from router.fr_keepout import fallback

import os
os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
R = Path("runs")
S = R / "wt/e10-v34-r1/runs/suites/dev-v2"
B = ["mppt-2420-hc_mppt-2420-hc", "pwm-2420-lus_pwm-2420-lus"]
out = {}
for b in B:
    name = "pcbench__" + b
    routed = R / "builder/pcb-bcw0/step3" / name / "routed.kicad_pcb"
    rep = drc.run(routed, rules_from=S / name / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
    json.dump(rep, open(R / "builder/pcb-bcw0" / f"step4_drc_{b[:4]}.json", "w"))
    cons = fallback.connections_pos(rep["report"])
    rows = []
    for net, ua, ub, pa, pb in cons:
        rows.append({"net": net, "a": pa, "b": pb, "gap_mm": round(math.dist(pa, pb), 2)})
    out[b] = rows
    print(b, len(rows), file=sys.stderr)
json.dump(out, open(R / "builder/pcb-bcw0/step4_opens.json", "w"), indent=0)
for b, rows in out.items():
    for r in rows:
        print(b[:4], r["net"], r["a"], r["b"], r["gap_mm"])
