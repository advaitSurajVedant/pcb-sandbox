"""E422: list zones in boards (all, or only those covering a point). usage: python3 scripts/e422_zones.py <routed> <designer> [x y]"""
import sys
import pcbnew
v = None
if len(sys.argv) > 4:
    v = pcbnew.VECTOR2I(pcbnew.FromMM(float(sys.argv[3])), pcbnew.FromMM(float(sys.argv[4])))
for tag, path in (("ours", sys.argv[1]), ("designer", sys.argv[2])):
    b = pcbnew.LoadBoard(path)
    for z in b.Zones():
        bb = z.GetBoundingBox()
        if v is not None and not bb.Contains(v):
            continue
        print(tag, "zone net=%r rule_area=%s layers=%s prio=%s bbox=%.1f,%.1f..%.1f,%.1f" % (
            z.GetNetname(), z.GetIsRuleArea(), [b.GetLayerName(l) for l in z.GetLayerSet().Seq()], z.GetAssignedPriority(),
            pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom())))
