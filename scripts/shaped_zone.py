"""system python (pcbnew): shaped_zone.py <in> <out> <spec.json>
spec = [{"net","layer","width","segs":[[x1,y1,x2,y2],...],"priority":n,"subtract":[[x1,y1,x2,y2,w],...]}]
Each zone outline = union of rectangles of `width` along segs (mm) minus rectangles along `subtract`. Prints one JSON."""
import json
import math
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
spec = json.load(open(sys.argv[3]))
N = lambda v: int(round(v * 1e6))  # noqa: E731


def rect(x1, y1, x2, y2, w):
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1e-9
    ux, uy = dx / L, dy / L
    h = w / 2
    px, py = -uy * h, ux * h
    pts = [(x1 - ux * h + px, y1 - uy * h + py), (x2 + ux * h + px, y2 + uy * h + py),
           (x2 + ux * h - px, y2 + uy * h - py), (x1 - ux * h - px, y1 - uy * h - py)]
    ps = pcbnew.SHAPE_POLY_SET()
    ps.NewOutline()
    for x, y in pts:
        ps.Append(N(x), N(y))
    return ps


pro = {}
try:
    pro = json.load(open(sys.argv[1].replace(".kicad_pcb", ".kicad_pro"))).get("board", {}).get("design_settings", {}).get("rules", {})
except Exception:
    pass
cl = max(float(pro.get("min_clearance", 0.2)), 0.1)
res = []
for s in spec:
    area = pcbnew.SHAPE_POLY_SET()
    for sg in s["segs"]:
        area.BooleanAdd(rect(*sg, s["width"]))
    for sg in s.get("subtract", []):
        area.BooleanSubtract(rect(*sg))
    area.Simplify()
    z = pcbnew.ZONE(b)
    z.SetLayer(b.GetLayerID(s["layer"]))
    z.SetNetCode(b.FindNet(s["net"]).GetNetCode())
    z.SetIsFilled(False)
    z.SetAssignedPriority(s.get("priority", 1))
    z.SetLocalClearance(N(cl))
    z.SetMinThickness(N(0.1))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.Outline().Append(area)
    b.Add(z)
    res.append(area.OutlineCount())
pcbnew.SaveBoard(sys.argv[2], b)
print(json.dumps({"outlines": res}))
