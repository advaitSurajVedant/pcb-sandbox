"""E063 step 1: route-map dataset from the designers' routed boards + plain-path baselines.

usage: python3 -m router.learn.routemap.data
Boards: designer boards of runs/builder/e062/hardness.jsonl (copper present). Connection = MST edge (build.table).
Crop: CELL mm grid, at most N x N cells centred on the pads' midpoint; connections whose pads do not fit are skipped
(counted). Channels (6): this-net pads F, B; other-net pads F, B; board-extent edge; endpoints. Target (2): this net's
copper F, B. Splits: 4 folds by board. Baselines scored on every connection of the held-out fold:
cover = share of the designer's copper cells (any layer) within 1 cell of the path; len = path cells / designer cells.
Writes runs/builder/e063/data.npz (crops, targets, endpoints, fold) and prints a JSON summary.
"""
import heapq
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from router.learn.difficulty import build, hardness  # noqa: E402

OUT = ROOT / "runs/builder/e063"
CELL = 0.25
N = 64
VIA = 10.0
NCH = 6


def disk(arr, cx, cy, r):
    h, w = arr.shape
    x0, x1 = max(0, int(cx - r - 1)), min(w, int(cx + r + 2))
    y0, y1 = max(0, int(cy - r - 1)), min(h, int(cy + r + 2))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    arr[y0:y1, x0:x1] |= ((xx - cx) ** 2 + (yy - cy) ** 2) <= r * r + 0.25


def line(arr, x1, y1, x2, y2):
    n = int(max(abs(x2 - x1), abs(y2 - y1)) * 2) + 1
    h, w = arr.shape
    for t in np.linspace(0, 1, n + 1):
        x, y = int(round(x1 + (x2 - x1) * t)), int(round(y1 + (y2 - y1) * t))
        if 0 <= x < w and 0 <= y < h:
            arr[y, x] = True


def dil(m, k=1):
    o = m.copy()
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            o |= np.roll(np.roll(m, dy, 0), dx, 1)
    return o


def crop_for(d, segs, a, b, net, ext):
    """Return (x[6,N,N] bool, y[2,N,N] bool, (ax,ay),(bx,by)) or None when the pads do not fit."""
    mx, my = (a[3] + b[3]) / 2, (a[4] + b[4]) / 2
    ox, oy = mx - N * CELL / 2, my - N * CELL / 2
    ax, ay = (a[3] - ox) / CELL, (a[4] - oy) / CELL
    bx, by = (b[3] - ox) / CELL, (b[4] - oy) / CELL
    if min(ax, ay, bx, by) < 3 or max(ax, ay, bx, by) > N - 4:
        return None
    x = np.zeros((NCH, N, N), bool)
    y = np.zeros((2, N, N), bool)
    for p in d["pads"]:
        cx, cy = (p[3] - ox) / CELL, (p[4] - oy) / CELL
        r = max(p[5] / CELL, 0.5)
        if cx < -r - 2 or cy < -r - 2 or cx > N + r + 2 or cy > N + r + 2:
            continue
        base = 0 if p[2] == net else 2
        if p[6] or p[8]:
            disk(x[base], cx, cy, r)
        if p[7] or p[8]:
            disk(x[base + 1], cx, cy, r)
    for (u, v) in segs:  # copper on the designer's path a->b: u, v = (layer, x_mm, y_mm)
        if u[0] == v[0]:
            line(y[u[0]], (u[1] - ox) / CELL, (u[2] - oy) / CELL, (v[1] - ox) / CELL, (v[2] - oy) / CELL)
        else:
            for L in (0, 1):
                line(y[L], (u[1] - ox) / CELL, (u[2] - oy) / CELL, (u[1] - ox) / CELL, (u[2] - oy) / CELL)
    yy, xx = np.mgrid[0:N, 0:N]
    gx, gy = ox + (xx + 0.5) * CELL, oy + (yy + 0.5) * CELL
    x[4] = (gx < ext[0]) | (gx > ext[2]) | (gy < ext[1]) | (gy > ext[3])
    disk(x[5], ax, ay, 1.0)
    disk(x[5], bx, by, 1.0)
    return x, y, (ax, ay), (bx, by)


def copper_path(tracks, pads, a, b, net):
    """Dijkstra over this net's copper from pad a to pad b; returns [((L,x,y),(L,x,y))...] of the path, or None."""
    adj = {}
    pos = {}

    def kk(x, y, L):
        k = (round(x / hardness.Q), round(y / hardness.Q), L)
        pos[k] = (L, x, y)
        return k

    def edge(u, v, w):
        adj.setdefault(u, []).append((v, w))
        adj.setdefault(v, []).append((u, w))

    pts = {0: [], 1: []}
    for k, n, x1, y1, x2, y2, lay in tracks:
        if n != net:
            continue
        if k == "v":
            u, v = kk(x1, y1, 0), kk(x1, y1, 1)
            edge(u, v, 0.0)
            pts[0].append((x1, y1, u))
            pts[1].append((x1, y1, v))
        else:
            L = 0 if lay == "F.Cu" else 1 if lay == "B.Cu" else None
            if L is None:
                continue
            u, v = kk(x1, y1, L), kk(x2, y2, L)
            edge(u, v, math.hypot(x2 - x1, y2 - y1) + 1e-6)
            pts[L].extend([(x1, y1, u), (x2, y2, v)])
    ends = []
    for p in (a, b):
        node = ("pad", p[0], p[1])
        for L, on in ((0, p[6]), (1, p[7])):
            if on:
                for x, y, k in pts[L]:
                    if math.hypot(x - p[3], y - p[4]) <= p[5] + 0.05:
                        edge(node, k, 0.0)
        ends.append(node)
    dist = {ends[0]: 0.0}
    prev = {}
    pq = [(0.0, 0, ends[0])]
    c = 0
    while pq:
        dd, _, u = heapq.heappop(pq)
        if u == ends[1]:
            break
        if dd > dist.get(u, 1e18):
            continue
        for w, wt in adj.get(u, []):
            nd = dd + wt
            if nd < dist.get(w, 1e18):
                dist[w] = nd
                prev[w] = u
                c += 1
                heapq.heappush(pq, (nd, c, w))
    if ends[1] not in prev:
        return None
    out = []
    u = ends[1]
    while u in prev:
        v = prev[u]
        if u in pos and v in pos:
            out.append((pos[v], pos[u]))
        u = v
    return out


def astar(cost, block, starts, goal_xy, layers_start, layers_goal):
    """cost[L,H,W] per-cell step cost (>0), block[L,H,W]; 8-neighbour, via VIA. Returns list of (L,y,x) or None."""
    nl, h, w = cost.shape
    gx, gy = goal_xy
    pq = []
    dist = {}
    prev = {}
    for L in layers_start:
        s = (L, starts[1], starts[0])
        dist[s] = 0.0
        heapq.heappush(pq, (0.0, 0.0, s))
    while pq:
        _, d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e18):
            continue
        L, yv, xv = u
        if xv == gx and yv == gy and L in layers_goal:
            path = [u]
            while u in prev:
                u = prev[u]
                path.append(u)
            return path[::-1]
        nb = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx or dy:
                    ny, nx = yv + dy, xv + dx
                    if 0 <= ny < h and 0 <= nx < w and not block[L, ny, nx]:
                        nb.append(((L, ny, nx), cost[L, ny, nx] * (1.414 if dx and dy else 1.0)))
        if nl > 1:
            o = 1 - L
            if not block[o, yv, xv]:
                nb.append(((o, yv, xv), VIA))
        for v, c in nb:
            nd = d + c
            if nd < dist.get(v, 1e18):
                dist[v] = nd
                prev[v] = u
                hh = math.hypot(v[2] - gx, v[1] - gy)
                heapq.heappush(pq, (nd + hh, nd, v))
    return None


def score(path_mask, target):
    t = target.any(0)
    if t.sum() == 0:
        return None
    cov = float((dil(path_mask) & t).sum() / t.sum())
    return cov, float(path_mask.sum() / t.sum())


def mask_of(path, shape):
    m = np.zeros(shape, bool)
    for L, yv, xv in path:
        m[yv, xv] = True
    return m


def routes(x, ends_a, ends_b, probs=None, cost_map=None):
    """Baseline routes. Returns dict name -> path mask (or None)."""
    (ax, ay), (bx, by) = ends_a, ends_b
    out = {}
    m = np.zeros((N, N), bool)
    line(m, ax, ay, bx, by)
    out["straight"] = m
    blk = np.stack([dil(x[2] | x[4], 1), dil(x[3] | x[4], 1)])
    own = dil(x[5], 1)
    start = (int(round(ax)), int(round(ay)))
    goal = (int(round(bx)), int(round(by)))
    for L in (0, 1):
        blk[L] &= ~own
        blk[L] &= ~(x[L] & ~x[2 + L])  # own-net pads stay passable
    unit = np.ones((2, N, N), np.float32)
    # layers a pad lives on
    la = [L for L in (0, 1) if x[L][start[1], start[0]]] or [0, 1]
    lb = [L for L in (0, 1) if x[L][goal[1], goal[0]]] or [0, 1]
    for name, ls in (("grid_1layer", [0, 1]), ("grid_2layer", None)):
        if ls is not None:
            best = None
            for L in la:
                if L in lb:
                    p = astar(unit[L:L + 1], blk[L:L + 1], start, goal, [0], [0])
                    if p and (best is None or len(p) < len(best)):
                        best = p
            out[name] = mask_of(best, (N, N)) if best else None
        else:
            p = astar(unit, blk, start, goal, la, lb)
            out[name] = mask_of(p, (N, N)) if p else None
    if probs is not None or cost_map is not None:
        cost = cost_map if cost_map is not None else (0.1 + 2.0 * (1 - probs)).astype(np.float32)
        p = astar(cost, blk, start, goal, la, lb)
        out["net"] = mask_of(p, (N, N)) if p else None
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    boards = []
    for line_ in open(ROOT / "runs/builder/e062/hardness.jsonl"):
        r = json.loads(line_)
        if r["source"] == "designer" and any(q.get("routed") for q in r["rows"]):
            boards.append(r["board"])
    boards = sorted(boards)
    X, Y, E, B = [], [], [], []
    skipped = 0
    for bid in boards:
        ref = ROOT / "data/boards" / bid / "reference.kicad_pcb"
        d = hardness.dump(ref)
        pads = d["pads"]
        bd = {"pads": [[p[0], p[1], p[2], p[3], p[4], p[5] * 2, p[8]] for p in pads], "clearance": 0.2, "width": 0.25,
              "layers": 2}
        rows = build.table(bd)
        by = {(p[0], p[1], p[2]): p for p in pads}
        xs = [p[3] for p in pads] + [t[2] for t in d["tracks"]]
        ys = [p[4] for p in pads] + [t[3] for t in d["tracks"]]
        ext = (min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1)
        for r in rows:
            a = by[(r["a"][0], r["a"][1], r["net"])]
            b = by[(r["b"][0], r["b"][1], r["net"])]
            segs = copper_path(d["tracks"], pads, a, b, r["net"])
            if not segs:
                continue
            c = crop_for(d, segs, a, b, r["net"], ext)
            if c is None or c[1].sum() < 3:
                skipped += 1
                continue
            X.append(c[0])
            Y.append(c[1])
            E.append([*c[2], *c[3]])
            B.append(bid)
        print(bid, len(X), file=sys.stderr)
    cnt = {}
    for b in B:
        cnt[b] = cnt.get(b, 0) + 1
    load = [0, 0, 0, 0]
    folds = {}
    for b in sorted(cnt, key=lambda q: -cnt[q]):
        f = load.index(min(load))
        folds[b] = f
        load[f] += cnt[b]
    boards = sorted(cnt)
    F = np.array([folds[b] for b in B])
    X, Y, E = np.array(X), np.array(Y), np.array(E, np.float32)
    np.savez_compressed(OUT / "data.npz", x=X, y=Y, e=E, fold=F, board=np.array(B))
    # baselines on every connection by fold (held-out = that fold)
    res = {}
    for name in ("straight", "grid_1layer", "grid_2layer"):
        res[name] = {}
    acc = {k: {f: [] for f in range(4)} for k in res}
    fails = {k: 0 for k in res}
    for i in range(len(X)):
        rt = routes(X[i], tuple(E[i][:2]), tuple(E[i][2:]))
        for k in res:
            if rt.get(k) is None:
                fails[k] += 1
                continue
            s = score(rt[k], Y[i])
            if s:
                acc[k][int(F[i])].append(s)
    summ = {"boards": len(boards), "connections": len(X), "cells": int(X.shape[0] * N * N), "skipped_too_long": skipped,
            "fold_boards": [sum(1 for b in boards if folds[b] == f) for f in range(4)],
            "fold_conns": [int((F == f).sum()) for f in range(4)], "baseline_fail": fails, "baselines": {}}
    for k in res:
        per = []
        for f in range(4):
            v = np.array(acc[k][f]) if acc[k][f] else np.zeros((0, 2))
            per.append([round(float(v[:, 0].mean()), 3) if len(v) else None,
                        round(float(np.median(v[:, 1])), 2) if len(v) else None])
        covs = [p[0] for p in per if p[0] is not None]
        summ["baselines"][k] = {"per_split_cover_lenratio": per, "mean_cover": round(float(np.mean(covs)), 3)}
    json.dump(summ, open(OUT / "step1_data.json", "w"), indent=1)
    print(json.dumps(summ)[:1500])


if __name__ == "__main__":
    main()
