"""E488 s2: blind two-layer rule (pads, other nets' pad lines, via cost) for Aleste KK0-2. Never reads designer copper except to score."""
import json, math, heapq, sys, itertools
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/advait/pcb-sandbox/scripts")
import e488_s1 as S
from e488_s1 import R, KK, KEY, CL, mst, crossers, plen, dist_pt_seg
pads = json.load(open(R + "runs/builder/e488/pads2.json"))
G = 1.0; W, H = 330, 260
cnt = np.zeros((H, W))
for a, b, n in CL:
    L = math.dist(a, b); k = max(2, int(L / 0.5)); cells = set()
    for i in range(k + 1):
        cells.add((int((a[1] + (b[1] - a[1]) * i / k) / G), int((a[0] + (b[0] - a[0]) * i / k) / G)))
    for r, c in cells:
        if 0 <= r < H and 0 <= c < W: cnt[r, c] += 1
by = {}
for p in pads: by.setdefault(p["net"], []).append(p)
def layers(p): return [l for l, f in ((0, p["f"]), (1, p["b"])) if f]
def fields(net):
    bl = np.zeros((2, H, W), bool); near = np.zeros((2, H, W), bool)
    for p in pads:
        if p["net"] == net: continue
        r = max(p["w"], p["h"]) / 2 + 0.7
        for y in range(int((p["y"] - r - 1) / G), int((p["y"] + r + 1) / G) + 1):
            for x in range(int((p["x"] - r - 1) / G), int((p["x"] + r + 1) / G) + 1):
                if 0 <= y < H and 0 <= x < W:
                    d = math.dist((x * G + .5, y * G + .5), (p["x"], p["y"]))
                    for l in layers(p):
                        if d < r + 0.5: bl[l, y, x] = True
                        elif d < r + 0.5 + 1.0: near[l, y, x] = True
    return bl, near
def astar(sp, tp, bl, near, w, pn, v):
    t = (int(tp["y"] / G), int(tp["x"] / G)); tl = set(layers(tp))
    s = (int(sp["y"] / G), int(sp["x"] / G))
    dist = {}; prev = {}; pq = []
    for l in layers(sp):
        dist[(l,) + s] = 0.0; heapq.heappush(pq, (math.dist(s, t), 0.0, (l,) + s))
    end = None
    while pq:
        f, d, u = heapq.heappop(pq)
        if d > dist[u] + 1e-9: continue
        if u[1:] == t and u[0] in tl: end = u; break
        l, r, c = u
        nb = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy or dx:
                    q = (l, r + dy, c + dx)
                    if 0 <= q[1] < H and 0 <= q[2] < W and (not bl[q] or q[1:] == t or q[1:] == s):
                        nb.append((q, math.hypot(dy, dx) * (1 + w * cnt[q[1], q[2]] + pn * near[q])))
        q = (1 - l, r, c)
        if not bl[q] or q[1:] == t or q[1:] == s: nb.append((q, v))
        for q, cst in nb:
            nd = d + cst
            if nd < dist.get(q, 1e18):
                dist[q] = nd; prev[q] = u; heapq.heappush(pq, (nd + math.dist(q[1:], t), nd, q))
    path = [end]
    while path[-1] not in [(l,) + s for l in layers(sp)] or path[-1] in prev and False:
        if path[-1] not in prev: break
        path.append(prev[path[-1]])
    return path[::-1]
def to_copper(path, sp, tp, net):
    pt = lambda n: ((n[2] + .5) * G, (n[1] + .5) * G)
    segs = []; vias = []
    segs.append(dict(net=net, layer="FB"[path[0][0]] and ("F.Cu" if path[0][0] == 0 else "B.Cu"), w=0.4, a=[sp["x"], sp["y"]], b=list(pt(path[0])), type="fix"))
    for u, q in zip(path[:-1], path[1:]):
        if u[0] != q[0]:
            vias.append(dict(net=net, x=pt(u)[0], y=pt(u)[1], dia=1.0, drill=0.5, type="fix", hop=None))
        else:
            segs.append(dict(net=net, layer="F.Cu" if u[0] == 0 else "B.Cu", w=0.4, a=list(pt(u)), b=list(pt(q)), type="fix"))
    segs.append(dict(net=net, layer="F.Cu" if path[-1][0] == 0 else "B.Cu", w=0.4, a=list(pt(path[-1])), b=[tp["x"], tp["y"]], type="fix"))
    # merge collinear same-layer runs
    out = []
    for s in segs:
        if out and out[-1]["layer"] == s["layer"] and out[-1]["b"] == s["a"]:
            a, b, c = out[-1]["a"], out[-1]["b"], s["b"]
            if abs((b[0]-a[0])*(c[1]-b[1]) - (b[1]-a[1])*(c[0]-b[0])) < 1e-6:
                out[-1]["b"] = s["b"]; continue
        if math.dist(s["a"], s["b"]) > 1e-9: out.append(s)
    return out, vias
def within(A, B, tol):
    tot = ok = 0
    for p, q in A:
        L = math.dist(p, q); k = max(1, int(L / 1.0))
        for i in range(k):
            m = (p[0] + (q[0] - p[0]) * (i + .5) / k, p[1] + (q[1] - p[1]) * (i + .5) / k)
            tot += L / k
            if min(dist_pt_seg(m, a, b) for a, b in B) <= tol: ok += L / k
    return ok / tot
des = json.load(open(R + "data/trunks-e484/" + KEY))
def run(cfg):
    w, pn, v = cfg; segs_all = []; vias_all = []
    for n in KK:
        ps = by[n]; bl, near = fields(n)
        P = [dict(x=p["x"], y=p["y"], f=p["f"], b=p["b"]) for p in ps]
        for a, b, _ in mst([dict(p, net=n) for p in ps]):
            sp = next(p for p in ps if (p["x"], p["y"]) == a); tp = next(p for p in ps if (p["x"], p["y"]) == b)
            path = astar(sp, tp, bl, near, w, pn, v)
            sg, vi = to_copper(path, sp, tp, n); segs_all += sg; vias_all += vi
    rs = [(tuple(s["a"]), tuple(s["b"])) for s in segs_all]
    ds = [(tuple(s["a"]), tuple(s["b"])) for s in des["segments"] if s["net"] in KK]
    mm = sum(math.dist(*x) for x in rs); mb = sum(math.dist(s["a"], s["b"]) for s in segs_all if s["layer"] == "B.Cu")
    row = dict(w=w, pn=pn, v=v, overlap=round(within(ds, rs, 3), 3), rule_in_des=round(within(rs, ds, 3), 3), cross_rule=sum(len(crossers([(tuple(x["a"]),tuple(x["b"])) for x in segs_all if x["net"]==n])) for n in KK),
               cross_des=sum(len(crossers([(tuple(x["a"]),tuple(x["b"])) for x in des["segments"] if x["net"]==n])) for n in KK), mm=round(mm), vias=len(vias_all), bshare=round(mb / mm, 2))
    json.dump(dict(row=row, segments=segs_all, vias=vias_all), open(R + "runs/builder/e488/rule2/%s_%s_%s.json" % cfg, "w"))
    return row
if __name__ == "__main__":
    import os; os.makedirs(R + "runs/builder/e488/rule2", exist_ok=True)
    cfgs = list(itertools.product([1, 3, 10], [0, 1, 3], [2, 10, 30])) if len(sys.argv) < 2 else [tuple(float(x) if '.' in x else int(x) for x in sys.argv[1:4])]
    with Pool(min(8, len(cfgs))) as P:
        rows = P.map(run, cfgs, chunksize=1)
    json.dump(rows, open(R + "runs/builder/e488/s2_sweep.json", "w"))
    for r in sorted(rows, key=lambda r: -r["overlap"]): print(r)
