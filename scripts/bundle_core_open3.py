"""usage: /usr/bin/python3 scripts/bundle_core_open3.py <step dir> <board id> <net> <name:core_stage|out>: all segments/vias of net."""
import sys

import pcbnew

d, bid, net, name = sys.argv[1:5]
b = pcbnew.LoadBoard(f"{d}/pcbench__{bid}/{name}.kicad_pcb")
for t in b.GetTracks():
    if t.GetNetname() != net:
        continue
    s, e = t.GetStart(), t.GetEnd()
    print(t.GetClass()[4:], b.GetLayerName(t.GetLayer()), "(%.3f,%.3f)->(%.3f,%.3f)" % (s.x / 1e6, s.y / 1e6, e.x / 1e6, e.y / 1e6), t.GetWidth() / 1e6)
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNetname() == net:
            q = p.GetPosition()
            print("PAD", f.GetReference(), p.GetNumber(), "(%.3f,%.3f)" % (q.x / 1e6, q.y / 1e6))
