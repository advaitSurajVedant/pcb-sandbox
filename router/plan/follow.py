"""E074 step 2: lay the bundle core's ribbons inside the traffic plan's corridors (opt-in; needs pcbnew).

corridors(path, d, rb, grid, pitch, budget_s) -> (r, stats): r has the shape of corridors.place_corridors output
({"placed", "left", "used"}), so core.plan can hand it to draw.draw unchanged.
A ribbon is mapped to the plan's chunks through its member connections (same net, nearest end points). Its corridor =
the tiles of those chunks' paths plus the tiles of its two ends, grown by one tile. Hardest first = largest history
cost on the path. A ribbon whose path crosses an overfull edge (or has no path) is skipped: Freerouting lays it."""
import math

from router.fr_keepout import corridors as C

from . import traffic


class Sub:
    """The coarse grid seen through a set of allowed cells."""

    def __init__(self, grid, allowed):
        self.g, self.allowed = grid, allowed

    def __getattr__(self, k):
        return getattr(self.g, k)

    def neighbours(self, ix, iy):
        return [n for n in self.g.neighbours(ix, iy) if (n[0], n[1]) in self.allowed]


def _tiles(path, W, H):
    N = W * H
    out = set()
    for t, e in path:
        r = e % N
        y, x = divmod(r, W)
        out.add((x, y))
        if t == "E":
            out.add((x + 1, y))
        elif t == "S":
            out.add((x, y + 1))
    return out


def _hard(path, hist):
    return sum(hist[t][e] for t, e in path)


def _match(c, planner_conns):
    """Index of the planner connection on c's net with the nearest end points, or None."""
    best, bd = None, 1e9
    pa, pb = c["a"], c["b"]
    for i, q in planner_conns.get(c["net"], ()):
        qa, qb = (q["a"]["x"], q["a"]["y"]), (q["b"]["x"], q["b"]["y"])
        dd = min(math.dist(pa, qa) + math.dist(pb, qb), math.dist(pa, qb) + math.dist(pb, qa))
        if dd < bd:
            best, bd = i, dd
    return best


def corridors(path, d, rb, grid, pitch, budget_s=60.0):
    from . import extract  # needs pcbnew
    m = extract.extract(str(path))
    p = traffic.plan(m, budget_s)
    g, W, H = p["grid_obj"], p["grid"]["W"], p["grid"]["H"]
    over = set(tuple(e) for e in p["overfull"])
    byn = {}
    for i, q in enumerate(m["conns"]):
        byn.setdefault(q["net"], []).append((i, q))
    by_id = {c["id"]: c for c in d["conns"]}
    info, skipped = [], []
    for gi, grp in enumerate(rb):
        tiles, hard, bad = set(), 0.0, None
        for cid in grp["conns"]:
            c = by_id[cid]
            j = _match(c, byn)
            ch = p["conn_chunk"][j] if j is not None else None
            if ch is None:
                continue
            pa = p["paths"][ch]
            if pa is None:
                bad = "no_path"
                break
            if any(tuple(e) in over for e in pa):
                bad = "overfull"
                break
            tiles |= _tiles(pa, W, H)
            hard = max(hard, _hard(pa, p["hist"]))
        if bad:
            skipped.append((gi, bad))
            continue
        a, b = C._ends(grp, by_id)
        for q in (a, b):
            tiles.add(traffic.tile_of(g, q[0], q[1]))
        grown = {(x + dx, y + dy) for x, y in tiles for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        info.append((gi, hard, grown))
    info.sort(key=lambda t: (-t[1], -len(rb[t[0]]["conns"])))
    allowed_cache = {}
    used, placed, left = {}, [], []
    for gi, hard, grown in info:
        grp = rb[gi]
        need = len(grp["conns"])
        a, b = C._ends(grp, by_id)
        s, t = grid.cell_of(*a), grid.cell_of(*b)
        cells = set()
        for ix in range(grid.nx):
            for iy in range(grid.ny):
                cx, cy = grid.x0 + (ix + .5) * grid.cell, grid.y0 + (iy + .5) * grid.cell
                if traffic.tile_of(g, cx, cy) in grown:
                    cells.add((ix, iy))
        cells |= {s, t}
        sub = Sub(grid, cells)
        best = None
        for layer in grid.layers:
            r = C._astar(sub, used, layer, need, s, t) if s != t else (0, [])
            if r is not None and (best is None or r[0] < best[0]):
                best = (r[0], layer, r[1])
        if best is None:
            left.append(gi)
            continue
        _, layer, sides = best
        for k in sides:
            used[k] = used.get(k, 0) + need
        placed.append({"group": gi, "layer": layer, "lanes": need, "cells": len(sides) + 1, "sides": sides})
    left += [gi for gi, _ in skipped]
    st = dict(plan_s=p["seconds"], plan_rounds=p["rounds"], plan_overfull=len(over), bundles=len(rb),
              bundles_skipped_overfull=sum(1 for _, w in skipped if w == "overfull"),
              bundles_skipped_nopath=sum(1 for _, w in skipped if w == "no_path"),
              bundles_no_corridor_fit=len(left) - len(skipped), bundles_placed=len(placed))
    return {"placed": placed, "left": left, "used": used}, st
