"""E465 s9: classify loose ends of the 98 ribbon segments on the locked board. Writes runs/builder/e465/s9_ends.json"""
import json, sys, math, collections
from pathlib import Path
R = Path(__file__).resolve().parents[1]
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else str(R / "runs/builder/e465/s8/locked.kicad_pcb"))
keys = set()
for s in json.load(open(R / "data/trunks-e465/karabas.json"))["segments"]:
    a, c = tuple(round(v, 3) for v in s["a"]), tuple(round(v, 3) for v in s["b"])
    keys.add((s["layer"], min(a, c), max(a, c)))
mm = lambda v: v / 1e6
pads = list(b.GetPads()); tracks = list(b.GetTracks())
segs = [t for t in tracks if t.GetClass() == "PCB_TRACK"]; vias = [t for t in tracks if t.GetClass() == "PCB_VIA"]
def pt(p): return (mm(p.x), mm(p.y))
rows = []; nrib = 0
for t in segs:
    a, c = pt(t.GetStart()), pt(t.GetEnd()); L = b.GetLayerName(t.GetLayer())
    k = (L, min(tuple(round(v, 3) for v in a), tuple(round(v, 3) for v in c)), max(tuple(round(v, 3) for v in a), tuple(round(v, 3) for v in c)))
    if k not in keys: continue
    nrib += 1
    for end, other in ((t.GetStart(), t.GetEnd()), (t.GetEnd(), t.GetStart())):
        ok = False; near = None
        for p in pads:
            if p.GetNetCode() == t.GetNetCode() and p.IsOnLayer(t.GetLayer()) and p.HitTest(end): ok = True; break
        if not ok:
            for v in vias:
                if v.GetNetCode() == t.GetNetCode() and v.HitTest(end): ok = True; break
        if not ok:
            for o in segs:
                if o is t or o.GetNetCode() != t.GetNetCode() or o.GetLayer() != t.GetLayer(): continue
                if o.GetStart() == end or o.GetEnd() == end: ok = True; break
        if ok: continue
        best = None
        for p in pads:
            d = math.hypot(mm(p.GetPosition().x) - mm(end.x), mm(p.GetPosition().y) - mm(end.y))
            if best is None or d < best[0]: best = (d, p)
        d, p = best
        rows.append(dict(net=t.GetNetname(), layer=L, end=[round(mm(end.x), 3), round(mm(end.y), 3)], len=round(mm(t.GetLength()), 2),
                         pad="%s.%s" % (p.GetParentFootprint().GetReference(), p.GetNumber()), pad_net=p.GetNetname(), d=round(d, 3),
                         padtype=("th" if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else "smd"), padlayer=b.GetLayerName(p.GetLayer()),
                         samenet=p.GetNetCode() == t.GetNetCode()))
json.dump(rows, open(R / "runs/builder/e465/s9_ends.json", "w"), indent=0)
print(nrib, len(rows), collections.Counter((r["samenet"], r["d"] < 0.6) for r in rows))
for r in rows[:30]: print(r["net"], r["layer"], r["end"], r["pad"], r["d"], r["padtype"], r["padlayer"], r["samenet"])
