"""E451 s1: does E448's per-gap bend check (lanes.Checker: pad bounding rect, worst-class w and clearance) agree with
E343's true-shape pad check, and does the designer's own copper at the same gaps pass it? Informational.
usage: PCB_E448=1 /usr/bin/python3 scripts/e451_s1.py karabas-nano   -> runs/builder/e451/rows.json"""
import sys, os, math, json
os.environ["PCB_E448"] = "1"
board = sys.argv[1]
src = open('scripts/e448_search.py').read().split("rows, out = [],")[0]
exec(compile(src, 'e448_search_head', 'exec'), globals())
import numpy as np
from router.fr_keepout import lanes as L, lane_ribbon_lay as LR
path = INP[board]
b = pcbnew.LoadBoard(path)
pads = [p for f in b.GetFootprints() for p in f.Pads()]
tomm = lambda v: v / 1e6
rows = []
CK = {}


def shape_dist(a, bb, pd, layer):
    """true distance segment a-bb to the pad polygon, via sampling the segment densely."""
    n = max(2, int(math.dist(a, bb) / 0.02))
    pts = np.array([(a[0] + (bb[0] - a[0]) * t / n, a[1] + (bb[1] - a[1]) * t / n) for t in range(n + 1)])
    return float(LR._poly_dist(LR._padpoly(pd, layer), pts).min())


def pad_of(rect, layer):
    for pd in pads:
        bb = pd.GetBoundingBox()
        if abs(tomm(bb.GetLeft()) - rect[0]) < 0.02 and abs(tomm(bb.GetTop()) - rect[1]) < 0.02 and abs(tomm(bb.GetRight()) - rect[2]) < 0.02:
            return pd
    return None


def judge(ck, a, bb, layer, net):
    """pads that fail the rect check on a-bb: [(rect_dist, shape_dist, class, own)]"""
    r = ck.w / 2 + ck.c
    out = []
    for rect, ly in ck.pads:
        if (ly and layer not in ly):
            continue
        dr = L.seg_rect(a, bb, rect)
        if dr < r:
            pd = pad_of(rect, layer)
            ds = shape_dist(a, bb, pd, pcbnew.F_Cu if layer == "F.Cu" else pcbnew.B_Cu) if pd else None
            cls = None
            if ds is not None:
                cls = "shape" if ds >= r + 0.001 else ("width" if ds >= LR.WMIN[0] / 2 + ck.c + 0.001 else "real") if hasattr(LR, "WMIN") else ("shape" if ds >= r + 0.001 else "real")
            out.append(dict(rect_d=round(dr, 3), shape_d=None if ds is None else round(ds, 3), cls=cls, need=round(r, 3), own=(pd.GetNetname() if pd else None)))
    return out


orig = L._e448_why


def why(ck, tri, layer, net):
    CK["ck"] = ck
    res = orig(ck, tri, layer, net)
    row = dict(net=net, layer=layer, tri=[[round(x, 3) for x in q] for q in tri], why=res)
    for nm, (a, bb) in (("in", (tri[0], tri[1])), ("out", (tri[1], tri[2]))):
        row[nm] = judge(ck, a, bb, layer, net)
    rows.append(row)
    return res


L._e448_why = why
d, grid, rb, pitch = setup(path)
r = corridor.search(rb, grid, d["conns"], pitch, None, None, None)
res = draw.draw(d, rb, grid, r["placed"], d["conns"])
st = res[1] if len(res) > 1 and isinstance(res[1], dict) else {}
ck = CK.get("ck")
# designer copper: for each failed bend, the designer's tracks of any net within 1 mm of the gap mid T = tri[1]
dp = Path(a_ := '') if False else None
sys.path.insert(0, 'tools')
import importlib.util
sp = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py"); A = importlib.util.module_from_spec(sp); sp.loader.exec_module(A)
des = Path("runs/suites/dev-v2/pcbench__karabas-nano_karabas-nano-revB/reference.kicad_pcb") if board == "karabas-nano" else A._designer(Path(".").resolve(), board)
db = pcbnew.LoadBoard(str(des))
trk = [(tomm(t.GetStart().x), tomm(t.GetStart().y), tomm(t.GetEnd().x), tomm(t.GetEnd().y), t.GetLayerName(), tomm(t.GetWidth()), t.GetNetname())
       for t in db.GetTracks() if t.GetClass() == "PCB_TRACK"]
dpads = [p for f in db.GetFootprints() for p in f.Pads()]
drows = []
for r_ in rows:
    T = r_["tri"][1]
    near = [t for t in trk if t[4] == r_["layer"] and L.seg_seg((t[0], t[1]), (t[2], t[3]), T, T) < 0.6]
    best = None
    for t in near:
        rr = ck.w / 2 + ck.c
        worst_rect = 1e9
        worst_shape = 1e9
        for rect, ly in ck.pads:
            if ly and r_["layer"] not in ly:
                continue
            dr = L.seg_rect((t[0], t[1]), (t[2], t[3]), rect)
            if dr < rr + 0.5:
                pd = None
                for q in dpads:
                    bb = q.GetBoundingBox()
                    if abs(tomm(bb.GetLeft()) - rect[0]) < 0.02 and abs(tomm(bb.GetTop()) - rect[1]) < 0.02 and abs(tomm(bb.GetRight()) - rect[2]) < 0.02:
                        pd = q
                        break
                if pd is not None and pd.GetNetname() == t[6]:
                    continue    # its own pad
                worst_rect = min(worst_rect, dr)
                if pd is not None:
                    worst_shape = min(worst_shape, shape_dist((t[0], t[1]), (t[2], t[3]), pd, pcbnew.F_Cu if r_["layer"] == "F.Cu" else pcbnew.B_Cu))
        if best is None or worst_rect < best[0]:
            best = (worst_rect, worst_shape, t[6], t[5])
    if best:
        wr = best[3] / 2
        drows.append(dict(rect_d=round(best[0], 3), shape_d=round(best[1], 3) if best[1] < 1e8 else None, net=best[2], w=best[3],
                          pass_rect=best[0] >= ck.w / 2 + ck.c - 1e-6,
                          pass_shape=best[1] >= best[3] / 2 + ck.c - 1e-6))
    else:
        drows.append(None)
os.makedirs('runs/builder/e451', exist_ok=True)
json.dump(dict(board=board, w=ck.w, c=ck.c, why=st.get("e448_why"), bends=rows, designer=drows), open('runs/builder/e451/rows.json', 'w'))
print(json.dumps(dict(n=len(rows), why=st.get("e448_why"), w=ck.w, c=ck.c)))
