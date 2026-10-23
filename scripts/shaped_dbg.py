"""system python: zones of a board: net, layer, outline count/area, filled outline count/area"""
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
for z in b.Zones():
    if z.GetIsRuleArea():
        continue
    for lay in z.GetLayerSet().Seq():
        fp = z.GetFilledPolysList(lay)
        print(z.GetNetname(), b.GetLayerName(lay), "out", z.Outline().OutlineCount(), round(z.Outline().Area() / 1e12, 2),
              "filled", fp.OutlineCount(), round(fp.Area() / 1e12, 2), "prio", z.GetAssignedPriority())
