import sys, json
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "router")
import e511_launch as L
out = {}
for arm in ("S0", "S1"):
    d = Path("runs/builder/e511") / arm
    pts = [("input", d / "input.kicad_pcb")]
    pts += [(f.stem, f) for f in sorted((d / "stages").glob("*.kicad_pcb"))]
    pts += [("p2-out-0", d / "fr-work/p2-out-0.kicad_pcb"), ("p2-out-1", d / "fr-work/p2-out-1.kicad_pcb"), ("final", d / "routed.kicad_pcb")]
    for name, f in pts:
        if not f.exists():
            continue
        try:
            s = L.board_stats(f)
            out[f"{arm}:{name}"] = [sum(s["wire_mm"].values()), list(s["wire_mm"].values()), s["vias"]]
        except Exception as e:
            out[f"{arm}:{name}"] = "ERR " + str(e)[:50]
json.dump(out, open("runs/builder/e511/stagewalk.json", "w"), indent=1)
for k, v in out.items():
    print(k, v)
