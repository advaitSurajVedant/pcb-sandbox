"""usage: /usr/bin/python3 scripts/bundle_core_open.py <step dir> <board id> <ref> <pad> <net>: where do the tracks of <net> end
near pad <ref>.<pad> in core_stage and out? Prints <= 14 lines."""
import math
import sys

import pcbnew

d, bid, ref, pad, net = sys.argv[1:6]
for name in ("core_stage", "out"):
    b = pcbnew.LoadBoard(f"{d}/pcbench__{bid}/{name}.kicad_pcb")
    fp = b.FindFootprintByReference(ref)
    pd = [p for p in fp.Pads() if p.GetNumber() == pad][0]
    c = pd.GetPosition()
    sz = pd.GetSize()
    print(name, "pad", c.x / 1e6, c.y / 1e6, "size", sz.x / 1e6, sz.y / 1e6, "layers", pd.GetLayerSet().Seq())
    best = []
    for t in b.GetTracks():
        if t.GetNetname() != net or t.GetClass() != "PCB_TRACK":
            continue
        for e in (t.GetStart(), t.GetEnd()):
            dist = math.hypot(e.x - c.x, e.y - c.y) / 1e6
            best.append((dist, b.GetLayerName(t.GetLayer()), e.x / 1e6, e.y / 1e6, t.GetWidth() / 1e6))
    best.sort()
    for x in best[:3]:
        print("  end dist %.3f layer %s at (%.3f,%.3f) w %.3f" % x)
