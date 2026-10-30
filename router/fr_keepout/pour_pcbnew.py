"""pcbnew helper for pour.py (system python, KiCad 9). layers <pcb> <net> | zone <in> <out> <net> <layer> <pro>
Prints one JSON line. The zone outline = board outline minus every keep-out rule area that forbids pours or tracks
on that layer."""
import json
import re
import sys

import pcbnew

cmd = sys.argv[1]
b = pcbnew.LoadBoard(sys.argv[2])
copper = list(b.GetEnabledLayers().CuStack())


def lname(l):
    return b.GetLayerName(l)


if cmd == "layers":
    net = sys.argv[3]
    key = re.sub(r"^[/+\-]+", "", net.split("/")[-1]).lstrip("+-").lower()
    order = [lname(l) for l in copper if key and key in lname(l).lower()]
    order += [lname(l) for l in copper if int(b.GetLayerType(l)) == int(pcbnew.LT_POWER) and lname(l) not in order]
    for n in (lname(pcbnew.B_Cu), lname(pcbnew.F_Cu)):
        if n not in order:
            order.append(n)
    print(json.dumps({"order": order}))
def add_zone(net, layer, pro_path, full=False):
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
    area = pcbnew.SHAPE_POLY_SET()
    if not b.GetBoardPolygonOutlines(area) or area.OutlineCount() == 0:
        raise SystemExit("no closed outline")
    cut = 0
    for z in b.Zones():
        if z.GetIsRuleArea() and z.IsOnLayer(lid) and (z.GetDoNotAllowCopperPour() or z.GetDoNotAllowTracks()):
            area.BooleanSubtract(z.Outline())
            cut += 1
    area.Simplify()
    if area.OutlineCount() == 0:
        raise SystemExit("keep-outs cover the board")
    z = pcbnew.ZONE(b)
    z.SetLayer(lid)
    z.SetNetCode(ni.GetNetCode())
    z.SetIsFilled(False)
    z.SetAssignedPriority(1 + max([zz.GetAssignedPriority() for zz in b.Zones()] or [0]))
    z.SetLocalClearance(int(cl * 1e6))
    z.SetMinThickness(int(minw * 1e6))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if full else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(int(0.5e6))
    z.SetThermalReliefSpokeWidth(int(0.5e6))
    z.Outline().Append(area)
    b.Add(z)
    return {"layer": layer, "clearance": cl, "min_width": minw, "keepouts_cut": cut}


if cmd == "zone":
    out, net, layer, pro_path = sys.argv[3:7]
    r = add_zone(net, layer, pro_path, len(sys.argv) > 7 and sys.argv[7] == "FULL")
    pcbnew.SaveBoard(out, b)
    print(json.dumps(r))
elif cmd == "zones":  # E222: zones <in> <out> <pro> <pairs.json>: several net/layer zones, one save
    out, pro_path, pairs = sys.argv[3:6]
    n = 0
    for net, layer in json.load(open(pairs)):
        add_zone(net, layer, pro_path)
        n += 1
    pcbnew.SaveBoard(out, b)
    print(json.dumps({"zones": n}))
