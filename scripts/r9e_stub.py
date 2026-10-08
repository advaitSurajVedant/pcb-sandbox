"""pcb-r9e step 3: synthetic GND stubs from J1 pad 6 (35.56, 25.4): which widths/lengths/directions clear starved_thermal."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.argv = sys.argv[:1]
import scripts.r9e_diag as base  # noqa: E402
from eval import drc, sexpr  # noqa: E402

PAD = (35.56, 25.4)


def seg(w, ang, ln, layer):
    x2, y2 = PAD[0] + ln * math.cos(math.radians(ang)), PAD[1] + ln * math.sin(math.radians(ang))
    txt = (f'(segment (start {PAD[0]} {PAD[1]}) (end {x2:.4f} {y2:.4f}) (width {w}) (layer "{layer}") '
           f'(net 5) (uuid "00000000-0000-4000-8000-0000000000{int(ang) % 100:02d}"))')
    return sexpr.parse(txt)


rows = []
r = base.trial("input", [])
drc_res = drc.run(base.tmp / "y.kicad_pcb", return_report=True)
for v in drc_res["report"]["violations"]:
    if v["type"] == "starved_thermal":
        print(v["description"], [(i["description"], i["pos"]) for i in v["items"]])
for layer in ("F.Cu", "B.Cu"):
    for w in (0.25, 0.5, 1.5):
        for ang in (0, 90, 180, 270):
            r = base.trial("", [seg(w, ang, 0.9, layer)])
            rows.append({"layer": layer, "w": w, "ang": ang, "starved": r["starved"], "errors": r["errors"]})
            print(json.dumps(rows[-1]))
Path("runs/builder/r9e_stub.json").write_text(json.dumps(rows, indent=1))
