"""E465 s1: lay karabas's bus sets as rigid ribbons, source pin row to target pin row, into a NEW store (data/trunks-e465).
Run: /usr/bin/python3 scripts/e465_lay.py   (needs pcbnew). Writes data/trunks-e465/karabas.json, runs/builder/e465/lay.kicad_pcb, table.json
Ribbon = one centreline from the grid search (lane_ribbon_lay.search, ribbon width swept against foreign pads/edge/earlier ribbons),
lanes at pitch w+clr+0.05 offset from it; the start/end are 1.5-4 mm outside the pin rows. Fan stubs pin->lane end are NOT laid."""
import sys, math, json, re, os, collections, importlib.util
sys.path.insert(0, ".")
import numpy as np
import pcbnew
from scipy.ndimage import binary_dilation, label
from scipy.spatial import cKDTree
from router.fr_keepout import lane_ribbon_lay as L

R = "runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/"
INP = R + "input.kicad_pcb"
DES = "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
OUT = "runs/builder/e465/"
os.makedirs(OUT, exist_ok=True)
os.makedirs("data/trunks-e465", exist_ok=True)
ap = L.ap
G = L.G
tomm = pcbnew.ToMM
SETS = [("J5", "RN5"), ("J6", "U2"), ("RN5", "U6"), ("J5", "U6"), ("U1", "U2")]
board = pcbnew.LoadBoard(INP)
rb = ap.bundles_only(INP)
bund = [b for b in rb["list"] if (b["a"], b["b"]) in SETS]
bund.sort(key=lambda b: SETS.index((b["a"], b["b"])))
pads = list(board.GetPads())
xs, ys = [], []
for g in board.GetDrawings():
    if g.GetLayer() == pcbnew.Edge_Cuts:
        bb = g.GetBoundingBox(); xs += [tomm(bb.GetLeft()), tomm(bb.GetRight())]; ys += [tomm(bb.GetTop()), tomm(bb.GetBottom())]
X0, Y0 = min(xs), min(ys)
W, H = int((max(xs) - X0) / G) + 1, int((max(ys) - Y0) / G) + 1
ridx = lambda x, y: (int(round((y - Y0) / G)), int(round((x - X0) / G)))
nc = board.GetAllNetClasses()
ns = board.GetDesignSettings().m_NetSettings.GetDefaultNetclass()
w = tomm(ns.GetTrackWidth()); clr = tomm(ns.GetClearance())
pe = w + clr + 0.05
edge = np.zeros((H, W), bool); edge[:6, :] = edge[-6:, :] = True; edge[:, :6] = edge[:, -6:] = True
# keepout (no-track) rule areas
for z in board.Zones():
    if z.GetIsRuleArea() and z.GetDoNotAllowTracks():
        bb = z.GetBoundingBox()
        i0, j0 = ridx(tomm(bb.GetLeft()), tomm(bb.GetTop())); i1, j1 = ridx(tomm(bb.GetRight()), tomm(bb.GetBottom()))
        for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
            pass
        edge[max(i0, 0):i1 + 1, max(j0, 0):j1 + 1] |= False  # not modelled: report only
nzones = sum(1 for z in board.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowTracks())


def pad_at(x, y):
    best = None
    for p in pads:
        q = p.GetPosition(); d = math.hypot(tomm(q.x) - x, tomm(q.y) - y)
        if d < 0.3 and p.GetNetCode() != 0 and (best is None or d < best[0]):
            best = (d, p)
    return best[1] if best else None


def pad_mask(layer, skip):
    m = np.zeros((H, W), bool)
    for p in pads:
        if not p.IsOnLayer(layer) or p.GetNetCode() in skip:
            continue
        b = p.GetBoundingBox()
        i0 = int(math.ceil((tomm(b.GetTop()) - Y0) / G)); j0 = int(math.ceil((tomm(b.GetLeft()) - X0) / G))
        i1 = int(math.floor((tomm(b.GetBottom()) - Y0) / G)); j1 = int(math.floor((tomm(b.GetRight()) - X0) / G))
        m[max(i0, 0):max(i1 + 1, 0), max(j0, 0):max(j1 + 1, 0)] = True
    return m


HD = []
CURSET = set()


def lane_hits(poly, layer, own_net, lanes_other):
    """pad/clearance hits of one lane: foreign pads on the layer closer than w/2+clr (exact polygon), other lanes closer than w+clr."""
    S = L._dense(poly); n = 0; worst = 9
    need = w / 2 + clr - 0.03
    for p in pads:
        if not p.IsOnLayer(layer) or p.GetNetCode() == own_net:
            continue
        b = p.GetBoundingBox()
        if (S[:, 0].min() > tomm(b.GetRight()) + 1 or S[:, 0].max() < tomm(b.GetLeft()) - 1 or S[:, 1].min() > tomm(b.GetBottom()) + 1 or S[:, 1].max() < tomm(b.GetTop()) - 1):
            continue
        d = L._poly_dist(L._padpoly(p, layer), S).min()
        if d < need:
            n += 1; worst = min(worst, d); HD.append((p.GetParentFootprint().GetReference() + "." + p.GetNumber(), round(float(d), 3), "SETNET" if p.GetNetCode() in CURSET else "foreign"))
    for o in lanes_other:
        if cKDTree(L._dense(o)).query(S, k=1)[0].min() < w + clr - 0.03:
            n += 1; HD.append(("lane-lane", 0))
    return n


laid = {pcbnew.F_Cu: np.zeros((H, W), bool), pcbnew.B_Cu: np.zeros((H, W), bool)}
lanes_by_layer = {pcbnew.F_Cu: [], pcbnew.B_Cu: []}
segs, report = [], []
for b in bund:
    pa = [pad_at(*e) for e in b["ends_a"]]; pb = [pad_at(*e) for e in b["ends_b"]]
    nets = [p.GetNetCode() for p in pa]
    n = len(nets)
    ca = np.mean(b["ends_a"], 0); cb = np.mean(b["ends_b"], 0)
    u = (cb - ca) / (np.linalg.norm(cb - ca) or 1)
    def outward(pp, c):
        fp = pp[0].GetParent().GetPosition()
        v = c - np.array([tomm(fp.x), tomm(fp.y)]); nn = np.linalg.norm(v)
        return v / nn if nn > 0.5 else u * (1 if c is ca else -1)
    oa, ob = outward(pa, ca), outward(pb, cb)
    Wr = (n - 1) * pe + w + 2 * clr
    info = dict(a=b["a"], b=b["b"], n=n, order=b["order"], dist=round(float(np.linalg.norm(cb - ca)), 1))
    best = None; whys = collections.Counter()
    for lay in (pcbnew.B_Cu, pcbnew.F_Cu):
        obst = pad_mask(lay, set(nets)) | edge | laid[lay]
        free = [~binary_dilation(obst, structure=L.line_elem(d, Wr)) for d in range(8)]
        lab = label(np.any(free, axis=0), structure=np.ones((3, 3), int))[0]
        done = False
        for ta in (1.5, 2.5, 4.0):
            for tb in (1.5, 2.5, 4.0):
                s = ca + oa * ta; e = cb + ob * tb
                cand = L.search(obst, Wr, ridx(*s), ridx(*e), 0.5, free, lab)
                whys[L.SEARCH_WHY[0] if not cand else "found"] += 1
                if cand:
                    P = L.simplify([(X0 + c[1] * G, Y0 + c[0] * G) for c in cand], 0.3)
                    ln = sum(math.dist(p, q) for p, q in zip(P, P[1:]))
                    if best is None or ln < best[0]:
                        best = (ln, lay, P)
                    done = True; break
            if done: break
    info["searches"] = dict(whys)
    if best is None:
        info["laid"] = False; report.append(info); continue
    ln, lay, P = best
    # lane order: nets sorted by source pin position across the ribbon's start direction
    nx, ny = -(P[1][1] - P[0][1]), P[1][0] - P[0][0]
    nn = math.hypot(nx, ny) or 1e-9; nx /= nn; ny /= nn
    order = sorted(range(n), key=lambda i: (b["ends_a"][i][0] - P[0][0]) * nx + (b["ends_a"][i][1] - P[0][1]) * ny)
    polys = [L.offset_pts(P, (k - (n - 1) / 2) * pe) for k in range(n)]
    hits = 0; CURSET.clear(); CURSET.update(nets)
    for k, i in enumerate(order):
        hits += lane_hits(polys[k], lay, nets[i], [q for kk, q in enumerate(polys) if kk != k])
        for q in lanes_by_layer[lay]:
            if cKDTree(L._dense(q)).query(L._dense(polys[k]), k=1)[0].min() < w + clr - 0.03:
                hits += 1
        for p, q in zip(polys[k], polys[k][1:]):
            segs.append(dict(net=board.GetNetInfo().GetNetItem(nets[i]).GetNetname(), layer="B.Cu" if lay == pcbnew.B_Cu else "F.Cu", w=w, a=[round(p[0], 4), round(p[1], 4)], b=[round(q[0], 4), round(q[1], 4)]))
    for q in polys:
        lanes_by_layer[lay].append(q)
        d = L._dense(q)
        for x, y in d:
            i, j = ridx(x, y)
            if 0 <= i < H and 0 <= j < W: laid[lay][i, j] = True
    laid[lay] = binary_dilation(laid[lay], iterations=int(math.ceil((w / 2) / G)) + 1)
    info['hit_detail'] = list(HD); HD.clear()
    info.update(laid=True, layer="B.Cu" if lay == pcbnew.B_Cu else "F.Cu", ribbon_mm=round(ln, 1), hits=hits, vias=0)
    report.append(info)
json.dump(dict(stats=dict(segments=len(segs), zones_not_modelled=nzones, w=w, clr=clr, pe=pe), segments=segs), open("data/trunks-e465/karabas.json", "w"))
txt = open(INP).read()
nets_ = {n: int(i) for i, n in re.findall(r'\(net (\d+) "([^"]*)"\)', txt)}
add = ['(segment (start %.4f %.4f) (end %.4f %.4f) (width %.3f) (layer "%s") (net %d))' % (s["a"][0], s["a"][1], s["b"][0], s["b"][1], s["w"], s["layer"], nets_[s["net"]]) for s in segs]
open(OUT + "lay.kicad_pcb", "w").write(txt.rstrip().rstrip(")") + "\n" + "\n".join(add) + "\n)\n")
r = ap.bundles_only(INP, OUT + "lay.kicad_pcb", DES)
seen = {}
for x in r["list"]:
    key = (x["a"], x["b"])
    if key in SETS and key not in seen:
        seen[key] = (x["ours_mm"], x["designer_mm"])
tot = sum(v[0] for v in seen.values()); des = sum(v[1] for v in seen.values())
json.dump(dict(report=report, side_by_side={"%s-%s" % k: v for k, v in seen.items()}, total=round(tot, 1), designer=round(des, 1)), open(OUT + "table.json", "w"), indent=1)
for i in report: print(i)
print({"%s-%s" % k: v for k, v in seen.items()}, round(tot, 1), "of", round(des, 1))
