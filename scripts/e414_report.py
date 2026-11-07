import json
from pathlib import Path
R = Path("/home/advait/pcb-sandbox/runs/builder/e414")
L = ["# E414 s1: lift one kept net at a time (informational)", "",
     "Base: runs/builder/e411/w<k>_out.kicad_pcb. Whole-board box, A* cap lifted, same via rules. Control = all other nets' tracks and vias lifted (pads kept). Script scripts/e414_lift.py (run by scripts/e414_run.sh), data runs/builder/e414/w<k>.json.", "",
     "| sq | connection | control | GND | VCC | CHUK_P1_C | CHUK_P_GND | RESET | own-3-net border cells (failed arms, max) |", "|---|---|---|---|---|---|---|---|---|"]
tot = {}
for wi in (0, 1, 2):
    d = json.load(open(R / ("w%d.json" % wi)))["arms"]
    for r in d["ctl"]["rows"]:
        key = (r["net"], str(r["a"]), str(r["b"]))
        cells, own = [], 0
        for arm in ("ctl", "GND", "VCC", "CHUK_P1_C", "CHUK_P_GND", "RESET"):
            m = [x for x in d[arm]["rows"] if (x["net"], str(x["a"]), str(x["b"])) == key][0]
            cells.append("laid" if m["found"] else "no")
            tot.setdefault(arm, 0)
            tot[arm] += m["found"]
            if not m["found"]:
                own = max(own, sum(m["border"]["own3_border"].values()))
        L.append("| w%d | %s %s->%s | %s | %s |" % (wi, r["net"], tuple(r["a"]), tuple(r["b"]), " | ".join(cells), own))
L.append("")
L.append("Laid of 9: " + ", ".join("%s %d" % (a, v) for a, v in tot.items()))
json.dump(tot, open(R / "totals.json", "w"))
open(R / "s1.md", "w").write("\n".join(L) + "\n")
print("\n".join(L[-14:]))
