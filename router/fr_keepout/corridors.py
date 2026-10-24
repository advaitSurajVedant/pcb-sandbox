"""One corridor per group on the coarse grid (pcb-fpxu step 4). No negotiated congestion: widest group first,
each takes its sides' capacity; a group with no fitting path on any layer is left to Freerouting."""
import heapq


def _ends(g, by_id):
    ux, uy = g["dir"]
    sa, sb = [0.0, 0.0], [0.0, 0.0]
    n = 0
    for cid in g["conns"]:
        c = by_id[cid]
        a, b = c["a"], c["b"]
        if (b[0] - a[0]) * ux + (b[1] - a[1]) * uy < 0:
            a, b = b, a
        sa[0] += a[0]
        sa[1] += a[1]
        sb[0] += b[0]
        sb[1] += b[1]
        n += 1
    return (sa[0] / n, sa[1] / n), (sb[0] / n, sb[1] / n)


def _astar(grid, used, layer, need, s, t):
    """Cheapest cell path s->t through sides with remaining capacity >= need on `layer`; (cost, sides) or None."""
    best = {s: 0}
    prev = {}
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == t:
            sides = []
            while u != s:
                p, k = prev[u]
                sides.append(k)
                u = p
            return d, sides
        if d > best.get(u, 1e18):
            continue
        for jx, jy, kind, sx, sy in grid.neighbours(*u):
            key = (kind, layer, sx, sy)
            if grid.capacity(kind, layer, sx, sy) - used.get(key, 0) < need:
                continue
            nd = d + 1
            v = (jx, jy)
            if nd < best.get(v, 1e18):
                best[v] = nd
                prev[v] = (u, key)
                heapq.heappush(pq, (nd, v))
    return None


def place_corridors(groups, grid, rules=None, conns=None, order=None):
    """groups: find_groups output; conns: the conns list it came from. Returns {"placed": [{group, layer,
    lanes, cells, sides}], "left": [group index], "used": {side key: lanes}}."""
    by_id = {c["id"]: c for c in (conns or ())}
    used, placed, left = {}, [], []
    if order is None:
        order = sorted(range(len(groups)), key=lambda i: -len(groups[i]["conns"]))
    for i in order:
        g = groups[i]
        need = len(g["conns"])
        a, b = _ends(g, by_id)
        s, t = grid.cell_of(*a), grid.cell_of(*b)
        best = None
        for layer in grid.layers:
            r = _astar(grid, used, layer, need, s, t) if s != t else (0, [])
            if r is not None and (best is None or r[0] < best[0]):
                best = (r[0], layer, r[1])
        if best is None:
            left.append(i)
            continue
        _, layer, sides = best
        for k in sides:
            used[k] = used.get(k, 0) + need
        placed.append({"group": i, "layer": layer, "lanes": need, "cells": len(sides) + 1, "sides": sides})
    return {"placed": placed, "left": left, "used": used}
