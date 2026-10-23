"""system python: print U1 pad groups of GND/+3V3 on the starter board"""
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
u = [f for f in b.GetFootprints() if f.GetReference() == "U1"][0]
print(u.GetPosition().x / 1e6, u.GetPosition().y / 1e6)
for p in u.Pads():
    if p.GetNetname() in ("GND", "+3V3"):
        bb = p.GetBoundingBox()
        print(p.GetNumber(), p.GetNetname(), round(bb.GetLeft() / 1e6, 2), round(bb.GetTop() / 1e6, 2),
              round(bb.GetRight() / 1e6, 2), round(bb.GetBottom() / 1e6, 2))
