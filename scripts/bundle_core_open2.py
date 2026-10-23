"""usage: /usr/bin/python3 scripts/bundle_core_open2.py <step dir> <board id> <net> <len_mm>: tracks of net with that length, in
core_stage and out (ends, layer), plus the nearest same-net pad to each end. <= 14 lines."""
import math
import sys

import pcbnew

d, bid, net, ln = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
for name in ("core_stage", "out"):
    b = pcbnew.LoadBoard(f"{d}/pcbench__{bid}/{name}.kicad_pcb")
    n = 0
    for t in b.GetTracks():
        if t.GetNetname() == net and t.GetClass() == "PCB_TRACK" and abs(t.GetLength() / 1e6 - ln) < 0.01:
            s, e = t.GetStart(), t.GetEnd()
            print(name, b.GetLayerName(t.GetLayer()), "(%.3f,%.3f)->(%.3f,%.3f)" % (s.x / 1e6, s.y / 1e6, e.x / 1e6, e.y / 1e6), "w", t.GetWidth() / 1e6)
            for q in (s, e):
                best = min(((math.hypot(q.x - p.GetPosition().x, q.y - p.GetPosition().y) / 1e6, f.GetReference(), p.GetNumber(), p.GetNetname())
                            for f in b.GetFootprints() for p in f.Pads()), key=lambda x: x[0])
                print("   nearest pad", "%.3f" % best[0], best[1:])
            n += 1
    print(name, "count", n)
