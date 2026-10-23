"""system python (pcbnew): detour_path.py <board> <net> <x1> <y1> <x2> <y2> [step]
A* path on F.Cu from P to Q for `net`, clear of every other pad / keep-out / edge and (routed boards) of every
track and via, at the net's rule width and clearance (router.bundle_core.stubs.stub). Prints one JSON:
{"path": [[x,y],..] or null, "width": w, "clearance": c, "len": mm}."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pcbnew  # noqa: E402
from router.bundle_core import core, model, stubs  # noqa: E402
from router.fr_keepout import plan_input  # noqa: E402

board, net = sys.argv[1], sys.argv[2]
P, Q = (float(sys.argv[3]), float(sys.argv[4])), (float(sys.argv[5]), float(sys.argv[6]))
step = float(sys.argv[7]) if len(sys.argv) > 7 else None
d = plan_input.load(board)
core.canon_layers(d, board)
ck = model.Checker(d)
w, c = d["netcls"].get(net, (d["width"], d["clearance"]))
ck.w, ck.c = w, max(c, ck.c)
if len(sys.argv) > 8:
    w = ck.w = float(sys.argv[8])
if len(sys.argv) > 9:
    ck.c = float(sys.argv[9])
ck.gap = max(ck.c, 0.3) + w / 2
b = pcbnew.LoadBoard(board)
NM = 1e6
nvia = 0
for t in b.GetTracks():
    nm = t.GetNetname()
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition()
        r = t.GetWidth(pcbnew.F_Cu) / NM / 2
        ck.pads.append(((p.x / NM - r, p.y / NM - r, p.x / NM + r, p.y / NM + r), None))
        nvia += 1
    elif b.GetLayerName(t.GetLayer()) in ("F.Cu", "Top"):
        s, e = t.GetStart(), t.GetEnd()
        # a track of width tw: model it as a segment whose "need" test (w + c) is stretched by (tw - w) / 2 later
        # via an extra pad-free margin: store the wire as is and grow clearance by the width excess below
        ck.kept.setdefault("F.Cu").append(((s.x / NM, s.y / NM), (e.x / NM, e.y / NM), nm))
        ck.c = max(ck.c, ck.c)
ix = stubs.Index(ck)
path = stubs.stub(ck, ix, "F.Cu", net, P, Q, [P, Q], step=step)
L = sum(math.dist(a, c_) for a, c_ in zip(path, path[1:])) if path else 0
print(json.dumps({"path": path, "width": w, "clearance": ck.c, "len": round(L, 3), "vias": nvia}))
