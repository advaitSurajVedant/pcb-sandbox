"""E465 s9: for each loose ribbon end, nearest same-net pad (type, layer, distance). Run with /usr/bin/python3."""
import json, math, sys, collections
from pathlib import Path
R = Path(__file__).resolve().parents[1]
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else str(R / "runs/builder/e465/s8/locked.kicad_pcb"))
rows = json.load(open(R / "runs/builder/e465/s9_ends.json"))
pads = list(b.GetPads()); out = []
for r in rows:
    nc = b.GetNetcodeFromNetname(r["net"]); x, y = r["end"]
    c = [(math.hypot(p.GetPosition().x / 1e6 - x, p.GetPosition().y / 1e6 - y), p) for p in pads if p.GetNetCode() == nc]
    d, p = min(c, key=lambda t: t[0])
    r2 = dict(r, tpad="%s.%s" % (p.GetParentFootprint().GetReference(), p.GetNumber()), td=round(d / 1.0, 3),
              tt="th" if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else "smd", tl=b.GetLayerName(p.GetLayer()),
              size=round(min(p.GetSizeX(), p.GetSizeY()) / 1e6, 2))
    out.append(r2)
json.dump(out, open(R / "runs/builder/e465/s9_tab.json", "w"), indent=0)
print(collections.Counter((o["tt"], o["tl"], o["layer"]) for o in out))
for o in out: print(o["net"], o["layer"], o["end"], "->", o["tpad"], o["td"], o["tt"], o["tl"], o["size"])
