"""usage: /usr/bin/python3 scripts/bundle_core_near.py <step dir> <board id> <ref> <pad> <radius_mm> [name=core_stage]: tracks/vias
(any net) with an end or point within radius of the pad centre; plus nets of other pads within radius. <= 30 lines."""
import math
import sys

import pcbnew

d, bid, ref, pad, rad = sys.argv[1:6]
rad = float(rad)
name = sys.argv[6] if len(sys.argv) > 6 else "core_stage"
b = pcbnew.LoadBoard(f"{d}/pcbench__{bid}/{name}.kicad_pcb")
pd = [p for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber() == pad][0]
c = pd.GetPosition()
print("pad", c.x / 1e6, c.y / 1e6, pd.GetNetname(), "layers", [b.GetLayerName(l) for l in pd.GetLayerSet().Seq()])


def seg_dist(t):
    s, e = t.GetStart(), t.GetEnd()
    dx, dy = e.x - s.x, e.y - s.y
    L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((c.x - s.x) * dx + (c.y - s.y) * dy) / L))
    return math.hypot(s.x + u * dx - c.x, s.y + u * dy - c.y) / 1e6


n = 0
for t in b.GetTracks():
    dd = seg_dist(t)
    if dd < rad and n < 16:
        s, e = t.GetStart(), t.GetEnd()
        print(t.GetClass()[4:], b.GetLayerName(t.GetLayer()), t.GetNetname(), "d=%.2f" % dd, "(%.2f,%.2f)->(%.2f,%.2f)" % (s.x / 1e6, s.y / 1e6, e.x / 1e6, e.y / 1e6), "w", t.GetWidth() / 1e6)
        n += 1
for f in b.GetFootprints():
    for p in f.Pads():
        q = p.GetPosition()
        dd = math.hypot(q.x - c.x, q.y - c.y) / 1e6
        if 0 < dd < rad:
            print("pad", f.GetReference(), p.GetNumber(), p.GetNetname(), "d=%.2f" % dd)
