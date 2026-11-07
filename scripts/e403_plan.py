"""E403 s1 (informational): per board, bundles, wires, and how many bundle wires a pad-clear one-layer trunk could carry.
/usr/bin/python3 scripts/e403_count.py <board_id> -> runs/builder/e403/<id>.json
Trunk ends: each pin pushed out of its pin row (away from the part's pad centroid) past the pad edge + clearance + half width;
fan-out from the pin to there is left to Freerouting. Walls: other nets' pads (bbox) + half track + clearance, edge band,
earlier trunks (other nets) + track + clearance. Per bundle the better layer (B/F) is kept; bundles in order of size. Grid 0.1 mm."""
import json, math, sys, time, ctypes
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation
import pcbnew
sys.path.insert(0, ".")
from router.fr_keepout import chain_trunk as C

OUT = Path("runs/builder/e403")
OUT.mkdir(parents=True, exist_ok=True)
G = 0.1
bid = sys.argv[1]
src = "data/boards/%s/input.kicad_pcb" % bid
bj = json.load(open("runs/builder/e332/%s.bundles.json" % bid))
res = {"board": bid, "bundles": bj["bundles"], "wires": bj["wires"]}
if not bj["list"]:
    res.update(laid=0, laid_wires=0, mm=0.0, why="no bundle")
    json.dump(res, open(OUT / (bid + ".json"), "w"))
    print(json.dumps(res))
    sys.exit()
b = pcbnew.LoadBoard(src)
tomm = pcbnew.ToMM
ns = b.GetDesignSettings().m_NetSettings.GetDefaultNetclass()
clr, w = max(tomm(ns.GetClearance()), 0.15), max(tomm(ns.GetTrackWidth()), 0.15)
bb = b.GetBoardEdgesBoundingBox()
x0, y0, x1, y1 = tomm(bb.GetX()) - 1, tomm(bb.GetY()) - 1, tomm(bb.GetRight()) + 1, tomm(bb.GetBottom()) + 1
H, W = int((y1 - y0) / G) + 1, int((x1 - x0) / G) + 1
pads = list(b.GetPads())
lay = {"F": pcbnew.F_Cu, "B": pcbnew.B_Cu}


def ci(x, y):
    return int(round((y - y0) / G)), int(round((x - x0) / G))


inflate = int(math.ceil((clr + w / 2) / G))
st = np.ones((2 * inflate + 1, 2 * inflate + 1), bool)


def padbox(p):
    r = p.GetBoundingBox()
    return tomm(r.GetX()), tomm(r.GetY()), tomm(r.GetRight()), tomm(r.GetBottom())


def fill(m, p, v):
    a, c, d, e = padbox(p)
    i0, j0 = ci(a, c)
    i1, j1 = ci(d, e)
    m[max(i0, 0):max(i1 + 1, 0), max(j0, 0):max(j1 + 1, 0)] = v


walls = {}
band = int(1.0 / G)
for L in "FB":
    m = np.zeros((H, W), bool)
    for p in pads:
        if p.IsOnLayer(lay[L]):
            fill(m, p, True)
    m = binary_dilation(m, st)
    m[:band, :] = m[-band:, :] = True
    m[:, :band] = m[:, -band:] = True
    walls[L] = m


def pad_at(x, y):
    best = None
    for p in pads:
        q = p.GetPosition()
        d = math.hypot(tomm(q.x) - x, tomm(q.y) - y)
        if d < 0.3 and p.GetNetCode() != 0 and (best is None or d < best[0]):
            best = (d, p)
    return best[1] if best else None


cent = {}
for p in pads:
    fp = p.GetParentFootprint()
    r = cent.setdefault(fp.GetReference(), [0, 0, 0])
    q = p.GetPosition()
    r[0] += tomm(q.x)
    r[1] += tomm(q.y)
    r[2] += 1
for k in cent:
    cent[k] = (cent[k][0] / cent[k][2], cent[k][1] / cent[k][2])
lib = C._lib


def astar(cost, s, g):
    out = np.zeros(400000, np.int32)
    popped = ctypes.c_long(0)
    src_ = np.array([s[0] * cost.shape[1] + s[1]], np.int32)
    n = lib.astar_grid(cost.ctypes.data_as(ctypes.c_void_p), cost.shape[0], cost.shape[1], src_.ctypes.data_as(ctypes.c_void_p), 1,
                       g[0], g[1], ctypes.c_float(1.0), out.ctypes.data_as(ctypes.c_void_p), len(out), ctypes.c_long(400000),
                       ctypes.byref(popped))
    return out[:n] if n > 0 else None


def lay_bundle(bd, L, occ):
    ax, bx = np.array(bd["ends_a"]), np.array(bd["ends_b"])
    got, add = [], np.zeros((H, W), bool)
    ends = []
    for pts, ref in ((ax, bd["a"]), (bx, bd["b"])):
        c = np.array(cent.get(ref, tuple(pts.mean(0))))
        d = pts[-1] - pts[0]
        nrm = np.array([-d[1], d[0]])
        nl = np.linalg.norm(nrm)
        nrm = nrm / nl if nl > 0 else np.array([0, 1.0])
        if np.dot(nrm, pts.mean(0) - c) < 0:
            nrm = -nrm
        ends.append(nrm)
    for k in range(len(ax)):
        pa, pb = pad_at(*ax[k]), pad_at(*bx[k])
        if pa is None or pb is None or pa.GetNetCode() != pb.GetNetCode():
            continue
        net = pa.GetNetCode()
        pts = []
        for p, nrm in ((pa, ends[0]), (pb, ends[1])):
            a, c, d, e = padbox(p)
            ext = (abs(nrm[0]) * (d - a) + abs(nrm[1]) * (e - c)) / 2
            q = p.GetPosition()
            push = ext + clr + w / 2 + 0.2
            pts.append((tomm(q.x) + nrm[0] * push, tomm(q.y) + nrm[1] * push))
        blocked = walls[L] | occ | add
        own = np.zeros((H, W), bool)
        for p in pads:
            if p.GetNetCode() == net and p.IsOnLayer(lay[L]):
                fill(own, p, True)
        blocked = blocked & ~binary_dilation(own, st)
        cost = np.where(blocked, np.inf, 1.0).astype(np.float32)
        s, g = ci(*pts[0]), ci(*pts[1])
        if not (0 <= s[0] < H and 0 <= s[1] < W and 0 <= g[0] < H and 0 <= g[1] < W):
            continue
        if not (np.isfinite(cost[s]) and np.isfinite(cost[g])):
            continue
        path = astar(cost, s, g)
        if path is None:
            continue
        ij = [(int(v) // W, int(v) % W) for v in path]
        m = np.zeros((H, W), bool)
        for i, j in ij:
            m[i, j] = True
        add |= binary_dilation(m, st)
        got.append((net, ij))
    return got, add


occ = {"F": np.zeros((H, W), bool), "B": np.zeros((H, W), bool)}
rows, t0, tot, totmm = [], time.time(), 0, 0.0
plan_segs = []


def simplify(ij):
    pts = [(x0 + j * G, y0 + i * G) for i, j in ij]
    out = [pts[0]]
    for k in range(1, len(pts) - 1):
        a, c, d = out[-1], pts[k], pts[k + 1]
        if abs((c[0] - a[0]) * (d[1] - c[1]) - (c[1] - a[1]) * (d[0] - c[0])) > 1e-6:
            out.append(c)
    out.append(pts[-1])
    return out
for bd in sorted(bj["list"], key=lambda x: -x["wires"]):
    best = None
    for L in "BF":
        got, add = lay_bundle(bd, L, occ[L])
        if best is None or len(got) > len(best[1]):
            best = (L, got, add)
    L, got, add = best
    occ[L] |= add
    for n, ij in got:
        if len(ij) < 2:
            continue
        nm = b.GetNetInfo().GetNetItem(n).GetNetname()
        sp = simplify(ij)
        for u, v in zip(sp, sp[1:]):
            plan_segs.append(dict(net=nm, layer="F.Cu" if L == "F" else "B.Cu", w=round(w, 4),
                                  a=[round(u[0], 4), round(u[1], 4)], b=[round(v[0], 4), round(v[1], 4)]))
    mm = sum(len(ij) for n, ij in got) * G
    rows.append({"a": bd["a"], "b": bd["b"], "wires": bd["wires"], "laid": len(got), "layer": L, "mm": round(mm, 1)})
    tot += len(got)
    totmm += mm
    if time.time() - t0 > 500:
        break
res.update(laid_wires=tot, laid=sum(1 for r in rows if r["laid"]), mm=round(totmm, 1), clr=clr, w=w, rows=rows[:40],
           secs=round(time.time() - t0))
json.dump(res, open(OUT / (bid + ".json"), "w"))
print(json.dumps({k: v for k, v in res.items() if k != "rows"}))

from router.fr_keepout import trunk_fix
key = trunk_fix.board_key(src)
Path("data/trunks").mkdir(exist_ok=True)
json.dump(dict(stats=dict(kept_segments=len(plan_segs), wires_laid=tot, mm=round(totmm, 1), source="E403 pad-clear A*"), segments=plan_segs,
               board_key=key, board=bid), open("data/trunks/%s.json" % key, "w"))
print("plan", bid, key, len(plan_segs))
