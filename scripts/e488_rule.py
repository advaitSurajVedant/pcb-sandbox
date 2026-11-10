import json, math, heapq, sys
import numpy as np
sys.path.insert(0, "/home/advait/pcb-sandbox/scripts")
from e488_s1 import *

G = 1.0
X0, Y0 = 0.0, 0.0
W, H = 330, 260
cnt = np.zeros((H, W))
for a, b, n in CL:
    L = math.dist(a, b); k = max(2, int(L / 0.5))
    cells = set()
    for i in range(k + 1):
        x = a[0] + (b[0] - a[0]) * i / k; y = a[1] + (b[1] - a[1]) * i / k
        cells.add((int(y / G), int(x / G)))
    for r, c in cells:
        if 0 <= r < H and 0 <= c < W:
            cnt[r, c] += 1
blocked = np.zeros((H, W), bool)
def block(netname):
    bl = np.zeros((H, W), bool)
    for p in pads:
        if p["net"] == netname:
            continue
        r = max(p["w"], p["h"]) / 2 + 0.7
        for y in range(int((p["y"] - r) / G), int((p["y"] + r) / G) + 1):
            for x in range(int((p["x"] - r) / G), int((p["x"] + r) / G) + 1):
                if 0 <= y < H and 0 <= x < W and math.dist((x * G + G / 2, y * G + G / 2), (p["x"], p["y"])) < r + 0.5:
                    bl[y, x] = True
    return bl


def astar(s, t, bl, w):
    s = (int(s[1] / G), int(s[0] / G)); t = (int(t[1] / G), int(t[0] / G))
    dist = {s: 0.0}; prev = {}; pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == t:
            break
        if d > dist[u] + 1e-9:
            continue
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if not dy and not dx:
                    continue
                v = (u[0] + dy, u[1] + dx)
                if not (0 <= v[0] < H and 0 <= v[1] < W):
                    continue
                if bl[v] and v != t:
                    continue
                nd = d + math.hypot(dy, dx) * (1 + w * cnt[v])
                if nd < dist.get(v, 1e18):
                    dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd + 0 * math.dist(v, t), v))
    path = [t]
    while path[-1] != s:
        path.append(prev[path[-1]])
    return [((c + .5) * G, (r + .5) * G) for r, c in path[::-1]]


def within(pts_a, segs_b, tol):
    # fraction of length of polyline a (sampled) within tol of segs_b
    tot = ok = 0
    for p, q in pts_a:
        L = math.dist(p, q); k = max(1, int(L / 1.0))
        for i in range(k):
            m = (p[0] + (q[0] - p[0]) * (i + .5) / k, p[1] + (q[1] - p[1]) * (i + .5) / k)
            tot += L / k
            if min(dist_pt_seg(m, a, b) for a, b in segs_b) <= tol:
                ok += L / k
    return ok / tot


des = json.load(open(R + "data/trunks-e484/" + KEY))
res = {}
for w in [0, 1, 3, 10, 30]:
    row = dict(des_in_rule=[], rule_in_des=[], cross_rule=0, cross_des=0, len_rule=0, len_des=0)
    for n in KK:
        ps = bynet[n]; bl = block(n)
        edges = mst(ps)
        rsegs = []
        for a, b, _ in edges:
            pa = astar(a, b, bl, w)
            rsegs += list(zip(pa[:-1], pa[1:]))
        dsegs = [(tuple(s["a"]), tuple(s["b"])) for s in des["segments"] if s["net"] == n]
        row["des_in_rule"].append(round(within(dsegs, rsegs, 3), 2))
        row["rule_in_des"].append(round(within(rsegs, dsegs, 3), 2))
        row["cross_rule"] += len(crossers(rsegs)); row["cross_des"] += len(crossers(dsegs))
        row["len_rule"] += round(plen(rsegs)); row["len_des"] += round(plen(dsegs))
    res[w] = row
    print(w, row)
json.dump(res, open(R + "runs/builder/e488/s1_rule.json", "w"))
