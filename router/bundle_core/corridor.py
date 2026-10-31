"""Corridor search: A* over the coarse grid of passages, a ribbon needing as many lanes as it has members.

OPEN_SPACE_COST (E061, switch --open-space-cost, default off = the parent's search): per ribbon, candidate paths (the
shortest path and a hugging path, on each layer) are each costed length + W * (separate usable free spaces the ribbon's
swath adds on its layer, counted by spaces.Spaces), and the cheapest is taken."""
import heapq
import os

from router.fr_keepout import corridors

OPEN_SPACE_COST = False
WEIGHT = 3.0   # cells of path length per added free space
HUG = 1.0      # extra step cost for a side with slack (hugging variant)


PEN_FILE = os.environ.get("PCB_E098_PEN", "")   # E098 (default off): npz from learn.corridor.pencache netpens
PEN_W = float(os.environ.get("PCB_E098_W", "0") or 0)  # cells of path length per unit of -log(p) of the network
_pen = {}
ORACLE = os.environ.get("PCB_E100_ORACLE_LAYER", "") == "1"  # E100 (default off): each bus on the designer's layer
E256_LAYERS = os.environ.get("PCB_E256_LAYERS", "")   # E256 (default off): routed board; each bus goes on the layer carrying most of its nets' copper
SRC = {"path": ""}  # set by core.plan: the input board path (designer copper = sibling ../arm1/input.kicad_pcb)


def _load_pen():
    if "z" not in _pen:
        import json
        import numpy as np
        z = np.load(PEN_FILE)
        _pen["z"] = ({k[2:]: z[k] for k in z.files if k.startswith("n:")}, json.loads(str(z["grid"])))
    return _pen["z"]


def _group_pen(g, by_id):
    """(2,H,W) mean of the group's nets' F/B penalty maps, or None when no net has one."""
    by, _ = _load_pen()
    ps = [by[by_id[c]["net"]][:2].astype("float32") for c in g["conns"] if by_id[c]["net"] in by]
    return sum(ps) / len(ps) if ps else None


def _astar_pen(grid, used, layer, need, s, t, pen, li, gp):
    """_corridors._astar with step cost 1 + PEN_W * pen of the cell entered, on layer index li."""
    x0, y0, T, W, H = gp
    cache = {}

    def cost(v):
        if v not in cache:
            ix = min(max(int((grid.x0 + (v[0] + 0.5) * grid.cell - x0) / T), 0), W - 1)
            iy = min(max(int((grid.y0 + (v[1] + 0.5) * grid.cell - y0) / T), 0), H - 1)
            cache[v] = 1.0 + PEN_W * float(pen[li, iy, ix])
        return cache[v]
    best, prev, pq = {s: 0.0}, {}, [(0.0, s)]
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
            v = (jx, jy)
            nd = d + cost(v)
            if nd < best.get(v, 1e18):
                best[v] = nd
                prev[v] = (u, key)
                heapq.heappush(pq, (nd, v))
    return None


def _place_steered(groups, grid, conns):
    """corridors.place_corridors with the network's cost in the search; the layer is the cheaper one."""
    by_id = {c["id"]: c for c in conns}
    gp = _load_pen()[1]
    used, placed, left = {}, [], []
    for i in sorted(range(len(groups)), key=lambda i: -len(groups[i]["conns"])):
        g = groups[i]
        need = len(g["conns"])
        a, b = corridors._ends(g, by_id)
        s, t = grid.cell_of(*a), grid.cell_of(*b)
        pen = _group_pen(g, by_id)
        best = None
        for li, layer in enumerate(grid.layers):
            if s == t:
                r = (0, [])
            elif pen is None:
                r = corridors._astar(grid, used, layer, need, s, t)
            else:
                r = _astar_pen(grid, used, layer, need, s, t, pen, li, gp)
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


def _oracle_layers():
    """{net name: layer carrying most of the designer's track length for it}, from the arm1 board beside the input."""
    import re
    from pathlib import Path
    if E256_LAYERS:
        import pcbnew
        b = pcbnew.LoadBoard(E256_LAYERS)
        acc = {}
        for tr in b.GetTracks():
            if tr.GetClass() != "PCB_TRACK":
                continue
            d = acc.setdefault(tr.GetNetname(), {})
            ly = b.GetLayerName(tr.GetLayer())
            d[ly] = d.get(ly, 0.0) + tr.GetLength() / 1e6
        return {n: max(d, key=d.get) for n, d in acc.items()}
    f = Path(SRC["path"]).parent.parent / "arm1" / "input.kicad_pcb"
    t = f.read_text()
    nets = {int(m.group(1)): m.group(2) for m in re.finditer(r'\n\t\(net (\d+) "([^"]*)"\)', t)}
    acc = {}
    for m in re.finditer(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*'
                         r'\(width [\d.]+\)\s*\(layer "([^"]+)"\)\s*\(net (\d+)\)', t):
        x1, y1, x2, y2, ly, n = m.groups()
        ln = ((float(x1) - float(x2)) ** 2 + (float(y1) - float(y2)) ** 2) ** 0.5
        d = acc.setdefault(nets.get(int(n), "?"), {})
        d[ly] = d.get(ly, 0.0) + ln
    return {n: max(d, key=d.get) for n, d in acc.items()}


def _place_oracle(groups, grid, conns):
    """corridors.place_corridors (shortest path, cheaper layer) with the layer fixed to the designer's majority layer
    of the group's nets; groups with no designer copper keep the free choice."""
    by_id = {c["id"]: c for c in conns}
    ol = _oracle_layers()
    used, placed, left = {}, [], []
    stat = {"forced": 0, "free": 0}
    for i in sorted(range(len(groups)), key=lambda i: -len(groups[i]["conns"])):
        g = groups[i]
        need = len(g["conns"])
        a, b = corridors._ends(g, by_id)
        s, t = grid.cell_of(*a), grid.cell_of(*b)
        votes = {}
        for c in g["conns"]:
            ly = ol.get(by_id[c]["net"])
            if ly:
                votes[ly] = votes.get(ly, 0) + 1
        want = max(votes, key=votes.get) if votes else None
        layers = [want] if want in grid.layers else list(grid.layers)
        stat["forced" if want in grid.layers else "free"] += 1
        best = None
        for layer in layers:
            r = (0, []) if s == t else corridors._astar(grid, used, layer, need, s, t)
            if r is not None and (best is None or r[0] < best[0]):
                best = (r[0], layer, r[1])
        if best is None:
            left.append(i)
            continue
        _, layer, sides = best
        for k in sides:
            used[k] = used.get(k, 0) + need
        placed.append({"group": i, "layer": layer, "lanes": need, "cells": len(sides) + 1, "sides": sides})
    print("E100 oracle layer:", stat, "left", len(left))
    return {"placed": placed, "left": left, "used": used}


def search(ribbons, grid, conns, pitch, spaces=None, log=None, order=None):
    """order: optional list of group indexes (default None = biggest group first)."""
    if (ORACLE or E256_LAYERS) and SRC["path"]:
        return _place_oracle(ribbons, grid, conns)
    if PEN_FILE and PEN_W > 0 and not OPEN_SPACE_COST:
        return _place_steered(ribbons, grid, conns)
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
