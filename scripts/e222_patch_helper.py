import re
p = "router/fr_keepout/pour_pcbnew.py"
s = open(p).read()
a = s.index('elif cmd == "zone":')
body = s[a:]
new = '''def add_zone(net, layer, pro_path, full=False):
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
'''
# keep the "layers" branch (it is an if; make next branch elif chain intact)
head = s[:a]
open(p, "w").write(head + new)
