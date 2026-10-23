"""usage (system python3): scripts/bundle_core_probe.py <board.kicad_pcb> x y r : pads and tracks within r mm of (x, y)."""
import sys

import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
x, y, r = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
M = 1e6
for fp in b.GetFootprints():
    for p in fp.Pads():
        q = p.GetPosition()
        if abs(q.x / M - x) < r and abs(q.y / M - y) < r:
            sz = p.GetSize()
            print("PAD", fp.GetReference(), p.GetNumber(), p.GetNetname(), round(q.x / M, 3), round(q.y / M, 3),
                  round(sz.x / M, 3), round(sz.y / M, 3), p.GetShape(), p.GetOrientationDegrees(),
                  [pcbnew.LayerName(l) for l in p.GetLayerSet().Seq()][:3])
for t in b.GetTracks():
    a, c = t.GetStart(), t.GetEnd()
    if min(abs(a.x / M - x), abs(c.x / M - x)) < r and min(abs(a.y / M - y), abs(c.y / M - y)) < r:
        print("TRK", t.GetNetname(), round(a.x / M, 3), round(a.y / M, 3), round(c.x / M, 3), round(c.y / M, 3),
              t.GetWidth() / M, t.GetLayerName())
