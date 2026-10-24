"""Corridor search: A* over the coarse grid of passages, a ribbon needing as many lanes as it has members.

OPEN_SPACE_COST (E061, switch --open-space-cost, default off = the parent's search): per ribbon, candidate paths (the
shortest path and a hugging path, on each layer) are each costed length + W * (separate usable free spaces the ribbon's
swath adds on its layer, counted by spaces.Spaces), and the cheapest is taken."""
import heapq

from router.fr_keepout import corridors

OPEN_SPACE_COST = False
WEIGHT = 3.0   # cells of path length per added free space
HUG = 1.0      # extra step cost for a side with slack (hugging variant)


def search(ribbons, grid, conns, pitch, spaces=None, log=None, order=None):
    """order: optional list of group indexes (default None = biggest group first)."""
    if not (OPEN_SPACE_COST and spaces is not None):
        return corridors.place_corridors(ribbons, grid, {"pitch": pitch}, conns, order)
    return _place(ribbons, grid, conns, pitch, spaces, log if log is not None else {})


def _ends(g, by_id):
    return corridors._ends(g, by_id)


def _astar(grid, used, layer, need, s, t, hug):
    best, prev, pq = {s: 0.0}, {}, [(0.0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == t:
            sides, cells = [], [u]
            while u != s:
                p, k = prev[u]
                sides.append(k)
                cells.append(p)
                u = p
            return d, sides, cells[::-1]
        if d > best.get(u, 1e18):
            continue
        for jx, jy, kind, sx, sy in grid.neighbours(*u):
            key = (kind, layer, sx, sy)
            slack = grid.capacity(kind, layer, sx, sy) - used.get(key, 0) - need
            if slack < 0:
                continue
            nd = d + 1 + (hug * min(1.0, slack / 4.0) if hug else 0.0)
            v = (jx, jy)
            if nd < best.get(v, 1e18):
                best[v] = nd
                prev[v] = (u, key)
                heapq.heappush(pq, (nd, v))
    return None


def _poly(grid, cells):
    c = grid.cell
    return [(grid.x0 + (ix + 0.5) * c, grid.y0 + (iy + 0.5) * c) for ix, iy in cells]


def _place(groups, grid, conns, pitch, sp, log):
    by_id = {c["id"]: c for c in conns}
    used, placed, left = {}, [], []
    after = []
    order = sorted(range(len(groups)), key=lambda i: -len(groups[i]["conns"]))
    for i in order:
        g = groups[i]
        need = len(g["conns"])
        a, b = _ends(g, by_id)
        s, t = grid.cell_of(*a), grid.cell_of(*b)
        cands = []
        for layer in grid.layers:
            if s == t:
                cands.append((0.0, 0.0, layer, [], [s]))
                continue
            seen = set()
            for hug in (0.0, HUG):
                r = _astar(grid, used, layer, need, s, t, hug)
                if r is None:
                    continue
                key = tuple(r[2])
                if key in seen:
                    continue
                seen.add(key)
                width = need * pitch
                pl = _poly(grid, r[2])
                if len(pl) > 1 and layer in sp.blk:
                    b0, b1 = sp.window_count(layer, [pl], width)
                else:
                    b0 = b1 = 0
                cands.append((len(r[1]) + WEIGHT * (b1 - b0), b1 - b0, layer, r[1], r[2]))
        if not cands:
            left.append(i)
            continue
        cost, dsp, layer, sides, cells = min(cands, key=lambda x: x[0])
        for k in sides:
            used[k] = used.get(k, 0) + need
        pl = _poly(grid, cells)
        if len(pl) > 1:
            for p0, p1 in zip(pl, pl[1:]):
                sp._cap(sp.blk[layer], p0, p1, need * pitch / 2 + sp.c)
        after.append(sp.total())
        placed.append({"group": i, "layer": layer, "lanes": need, "cells": len(sides) + 1, "sides": sides})
    log["after_bundle"] = after
    return {"placed": placed, "left": left, "used": used}
