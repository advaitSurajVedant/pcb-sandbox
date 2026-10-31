"""pcbnew helper for local_fill.py (system python, KiCad 9).
box <in> <out> <net> <layer> <x0> <y0> <x1> <y1> <THERMAL|FULL> <pro>
Adds one rectangular zone of <net> on <layer>, minus keep-out rule areas on that layer. Prints one JSON line."""
import json
import sys

import pcbnew

_, _, inp, out, net, layer, x0, y0, x1, y1, conn, pro_path = sys.argv[:12]
b = pcbnew.LoadBoard(inp)
lid = b.GetLayerID(layer)
ni = b.FindNet(net)
if ni is None:
    raise SystemExit("no net " + net)
try:
    rl = json.load(open(pro_path)).get("board", {}).get("design_settings", {}).get("rules", {})
except Exception:
    rl = {}
cl = max(float(rl.get("min_clearance", 0.2)), 0.1)
minw = max(float(rl.get("min_track_width", 0.2)), 0.1)
mm = lambda v: int(round(float(v) * 1e6))
area = pcbnew.SHAPE_POLY_SET()
area.NewOutline()
for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
    area.Append(mm(x), mm(y))
edge = pcbnew.SHAPE_POLY_SET()
if b.GetBoardPolygonOutlines(edge) and edge.OutlineCount():
    area.BooleanIntersection(edge)
for z in b.Zones():
    if z.GetIsRuleArea() and z.IsOnLayer(lid) and (z.GetDoNotAllowCopperPour() or z.GetDoNotAllowTracks()):
        area.BooleanSubtract(z.Outline())
area.Simplify()
if area.OutlineCount() == 0:
    raise SystemExit("box empty")
z = pcbnew.ZONE(b)
z.SetLayer(lid)
z.SetNetCode(ni.GetNetCode())
z.SetIsFilled(False)
z.SetAssignedPriority(1 + max([zz.GetAssignedPriority() for zz in b.Zones()] or [0]))
z.SetLocalClearance(mm(cl))
z.SetMinThickness(mm(minw))
z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if conn == "FULL" else pcbnew.ZONE_CONNECTION_THERMAL)
z.SetThermalReliefGap(mm(0.5))
z.SetThermalReliefSpokeWidth(mm(max(0.5, minw)))
z.Outline().Append(area)
b.Add(z)
pcbnew.SaveBoard(out, b)
print(json.dumps({"ok": 1}))
