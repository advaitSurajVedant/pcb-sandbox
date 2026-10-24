"""E074 step 2: lay the bundle core's ribbons inside the traffic plan's corridors (opt-in; needs pcbnew).

corridors(path, d, rb, grid, pitch, budget_s) -> (r, stats): r has the shape of corridors.place_corridors output
({"placed", "left", "used"}), so core.plan can hand it to draw.draw unchanged.
A ribbon is mapped to the plan's chunks through its member connections (same net, nearest end points). Its corridor =
the tiles of those chunks' paths plus the tiles of its two ends, grown by one tile. Hardest first = largest history
cost on the path. A ribbon whose path crosses an overfull edge (or has no path) is skipped: Freerouting lays it."""
import json
import math
import os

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


LAST = {}  # the plan of the last corridors() call (read by lay_rest)


def corridors(path, d, rb, grid, pitch, budget_s=60.0):
    from . import extract  # needs pcbnew
    m = extract.extract(str(path))
    hook = None
    if os.environ.get("PCB_PRIOR_PEN"):  # E076 (default off): chunk tile costs precomputed by learn.corridor.pencache
        pens = json.load(open(os.environ["PCB_PRIOR_PEN"]))
        hook = lambda m_, g_, ch_: pens  # noqa: E731
    p = traffic.plan(m, budget_s, prior=hook)
    g, W, H = p["grid_obj"], p["grid"]["W"], p["grid"]["H"]
    over = set(tuple(e) for e in p["overfull"])
    LAST.clear()
    LAST.update(m=m, p=p, path=str(path))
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


def part_clearance(d, ck, path):
    """E074 step 5: the board's own rule file loosens the clearance at the pads of some parts ("fine pitch REF" rules
    of the scorer's rule set: clearance min X where one item is that part's). Returns {pad index: clearance} for the
    pads of those parts, never below the checker's mask margin floor; {} when there is no rule file."""
    import re
    from pathlib import Path
    refs = d.get("obst_ref")
    dru = Path(path).with_suffix(".kicad_dru") if path else None
    if not refs or dru is None or not dru.is_file() or len(refs) != len(ck.pads):
        return {}
    floor = 2 * d.get("mask_mm", 0.0) + 0.01
    rule = {}
    for ln in dru.read_text().splitlines():
        m = re.search(r"memberOfFootprint\('([^']+)'\).*constraint clearance \(min ([0-9.]+)mm\)", ln)
        if m:
            rule[m.group(1)] = max(float(m.group(2)), floor)
    return {i: rule[r] for i, r in enumerate(refs) if r in rule and rule[r] < ck.c}


def lay_rest(d, lanes, st, cap_s=60.0):
    """E074 step 4: every connection of the board that the core did not lay is laid ONE AT A TIME, hardest plan edge
    first, by the core's own fine-grid search (straight/one-layer stub, else two-layer route2) confined to the tiles of
    its plan path plus one tile, pad to pad. Kept copper stays (no whole-bundle drop); a failure is left to Freerouting.
    Edits lanes and st (vias, via_owner, left_reasons, counts) in place; returns a stats dict."""
    import time
    from router.bundle_core import model, stubs, draw
    m, p = LAST["m"], LAST["p"]
    g, W, H = p["grid_obj"], p["grid"]["W"], p["grid"]["H"]
    byn = {}
    for i, q in enumerate(m["conns"]):
        byn.setdefault(q["net"], []).append((i, q))
    vias, owner = st.setdefault("vias", []), st.setdefault("via_owner", [])
    made = {ln["conn"] for ln in lanes}
    ck = model.Checker(d)
    ck.padc = part_clearance(d, ck, LAST.get("path"))
    if len(d.get("obst_net") or ()) == len(ck.pads):
        ck.padnet = d["obst_net"]
    ix = stubs.Index(ck)
    draw._rebuild(d, ck, lanes, vias, owner)
    todo, why = [], {"no_path": 0}
    for c in d["conns"]:
        if c["id"] in made:
            continue
        j = _match(c, byn)
        ch = p["conn_chunk"][j] if j is not None else None
        pa = p["paths"][ch] if ch is not None else None
        if ch is not None and pa is None:
            why["no_path"] += 1
            continue
        pa = pa or []  # a connection inside one part has no chunk: its corridor is its two end tiles + 1
        tiles = _tiles(pa, W, H) | {traffic.tile_of(g, *c["a"][:2]), traffic.tile_of(g, *c["b"][:2])}
        grown = {(x + dx, y + dy) for x, y in tiles for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        todo.append((_hard(pa, p["hist"]) if pa else -1.0, c, grown))
    todo.sort(key=lambda t: -t[0])
    t0 = time.monotonic()
    laid = tried = 0
    why.update(no_fit=0, time=0)
    via = d.get("via")
    for _, c, grown in todo:
        if time.monotonic() - t0 > cap_s or (d.get("deadline") and time.monotonic() > d["deadline"]):
            why["time"] += 1
            continue
        tried += 1
        conf = lambda q, grown=grown: traffic.tile_of(g, q[0], q[1]) in grown
        r = draw._probe(ck, ix, c, via, half=True, confine=conf)
        if not r:
            why["no_fit"] += 1
            continue
        draw._add(d, ck, c, r[0], list(r[1]), lanes, vias, owner)
        laid += 1
    st["core_total"] = len({ln["conn"] for ln in lanes})
    return dict(one_by_one_todo=len(todo), one_by_one_tried=tried, one_by_one_laid=laid, one_by_one_why=why,
                one_by_one_s=round(time.monotonic() - t0, 1))
