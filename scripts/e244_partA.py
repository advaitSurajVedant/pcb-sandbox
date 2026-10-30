"""E244 step2 Part A: planned footprints (all dpts of a bus's wires, width W) of different buses closer than W+CLR on one layer.
usage: e244_partA.py <plan.json>"""
import json, math, sys
import numpy as np
p = json.load(open(sys.argv[1]))
bd = p["bundles"]
W, CLR = 0.2032, 0.254
by = {}
for w in bd:
    if w.get("dpts"):
        by.setdefault(w["bundle"] if w["bundle"] is not None else ("s", id(w)), []).append(w)
segs = []   # (bus, layer, x0,y0,x1,y1)
for gk, ws in by.items():
    for w in ws:
        d = w["dpts"]
        for u, v in zip(d, d[1:]):
            if u[:2] != v[:2]:
                segs.append((gk, int(u[2]), u[0], u[1], v[0], v[1]))
def sd(a, b):
    ax, ay, bx, by_, = a[2:6]
    cx, cy, dx, dy = b[2:6]
    # sample-based distance (fine for 0.05 mm)
    n = max(int(math.dist((ax, ay), (bx, by_)) / 0.05), 1)
    m = max(int(math.dist((cx, cy), (dx, dy)) / 0.05), 1)
    P = np.array([(ax + (bx - ax) * t / n, ay + (by_ - ay) * t / n) for t in range(n + 1)])
    Q = np.array([(cx + (dx - cx) * t / m, cy + (dy - cy) * t / m) for t in range(m + 1)])
    return np.sqrt(((P[:, None] - Q[None]) ** 2).sum(-1)).min()
pairs = {}
for i, a in enumerate(segs):
    for b in segs[i + 1:]:
        if a[0] == b[0] or a[1] != b[1]:
            continue
        if min(a[2], a[4]) - max(b[2], b[4]) > 1 or min(b[2], b[4]) - max(a[2], a[4]) > 1 or min(a[3], a[5]) - max(b[3], b[5]) > 1 or min(b[3], b[5]) - max(a[3], a[5]) > 1:
            continue
        if sd(a, b) < W + CLR - 0.02:
            k = tuple(sorted((str(a[0]), str(b[0]))))
            pairs[k] = pairs.get(k, 0) + 1
print(json.dumps(dict(buses=len(by), tight_pairs=len(pairs), segs_tight=sum(pairs.values()), pairs={"|".join(k): v for k, v in list(pairs.items())[:10]})))
