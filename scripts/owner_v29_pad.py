"""/usr/bin/python3 owner_v29_pad.py <board> <ref> <pad> : print pad info + vias near it."""
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
for fp in b.GetFootprints():
    if fp.GetReference() != sys.argv[2]:
        continue
    for p in fp.Pads():
        if p.GetNumber() != sys.argv[3]:
            continue
        pos, sz = p.GetPosition(), p.GetSize()
        print("pad", pos.x / 1e6, pos.y / 1e6, "size", sz.x / 1e6, sz.y / 1e6, "shape", p.GetShape(),
              "net", p.GetNetCode(), p.GetNetname(), "layers", [b.GetLayerName(l) for l in p.GetLayerSet().Seq()],
              "attr", p.GetAttribute(), "angle", p.GetOrientationDegrees())
        for t in b.GetTracks():
            if t.GetClass() == "PCB_VIA":
                q = t.GetPosition()
                if abs(q.x - pos.x) < 3e6 and abs(q.y - pos.y) < 3e6:
                    print("via", q.x / 1e6, q.y / 1e6, t.GetNetname(), t.GetWidth() / 1e6, t.GetDrillValue() / 1e6)
