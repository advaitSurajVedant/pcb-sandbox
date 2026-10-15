"""pcb-80j5 (placement-v9): corridor-room pass. Pure python; works on a placer.Placer after refine.

setup(pl, required)   -> bool   required connections mapped to pad keys; coarse grid with the fixed parts' copper
score(pl)             -> (groups, corridors placed, required length mm, left groups' connection ids)
room(pl, t_end, ...)  -> stats  parts at the ends of groups with no corridor try nearby legal cells and turns
"""
import copy
import json
import math
import time

from router.fr_keepout import coarse_grid, corridors, groups

WIDTH = 0.2  # track width assumed for the coarse grid (mm); clearance is the board's
LEN_TOL = 1.02


def mst_pairs(pts):
    """Prim over [(x, y, tag)] -> [(i, j)] (same as plan_input.mst_pairs, which imports pcbnew)."""
    n = len(pts)
    if n < 2:
        return []
    inT = [False] * n
    best = [(math.inf, -1)] * n
    best[0] = (0.0, -1)
    out = []
    for _ in range(n):
        u = min((i for i in range(n) if not inT[i]), key=lambda i: best[i][0])
        inT[u] = True
        if best[u][1] >= 0:
            out.append((best[u][1], u))
        for v in range(n):
            if not inT[v]:
                d = math.hypot(pts[u][0] - pts[v][0], pts[u][1] - pts[v][1])
                if d < best[v][0]:
                    best[v] = (d, u)
    return out


def setup(pl, required):
    prob = pl.p
    keymap = {}
    for p_ in prob.parts:
        pk = p_.get("pk")
        if pk is None:
            return False
        d = {}
        for idx, key in enumerate(pk):
            ref, num, fx, fy = key.split("|")
            d.setdefault((ref, num), []).append((int(fx), int(fy), idx))
        keymap[p_["uuid"]] = (p_, d)
    free_idx = {p_["uuid"]: k for k, p_ in enumerate(prob.free)}
    eps = []
    for cl in json.load(open(required))["groups"]:
        pts = []
        for key in cl:
            u, ref, num, pos = key.split("|")
            if u not in keymap:
                continue
            cands = keymap[u][1].get((ref, num), [])
            if not cands:
                continue
            fx, fy = (int(v) for v in pos.split(","))
            c = min(cands, key=lambda t: abs(t[0] - fx) + abs(t[1] - fy))
            p_ = keymap[u][0]
            net = (p_["pads"] if not p_["free"] else p_["var"][0]["pads"])[c[2]][0]
            pts.append((free_idx.get(u, -1), c[2], net, u))
        eps.append(pts)
    pl.cr_eps = eps
    pl.cr_fixed = {p_["uuid"]: p_ for p_ in prob.fixed}
    clr = float(prob.dump.get("clr", 0.2))
    pl.cr_clr = clr
    pl.cr_pitch = WIDTH + clr
    pl.cr_layers = ["F.Cu", "B.Cu"]
    L = pl.cr_layers
    x0, y0, x1, y1 = prob.bbox
    base = coarse_grid.CoarseGrid((x0, y0, x1, y1), 4 * pl.cr_pitch, pl.cr_pitch, L)
    for ring in prob.dump["area"]:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            base.add_segment(a[0], a[1], b[0], b[1], 0.1, L, clr)
    for p_ in prob.fixed:
        for t in p_.get("cu", []):
            base.add_obstacle(tuple(t), [L[p_["side"]]], clr)
        for t in p_.get("th", []):
            base.add_obstacle(tuple(t), L, 0.0)
    pl.cr_base = base
    return bool(eps)


def _abs(pl, k, pos):
    r, i, j = pos
    cx, cy = pl.corner(i, j)
    v = pl.p.free[k]["var"][r]
    bx = v["box"]
    ox, oy = cx + pl.p.mg[k] - bx[0], cy + pl.p.mg[k] - bx[1]
    sh = lambda t: (t[0] + ox, t[1] + oy, t[2] + ox, t[3] + oy)  # noqa: E731
    return [(x + ox, y + oy) for _n, x, y in v["pads"]], [sh(t) for t in v.get("cu", [])], [sh(t) for t in v.get("th", [])]


def score(pl, want_left=False):
    grid = copy.copy(pl.cr_base)
    grid._blk = {k_: list(v) for k_, v in pl.cr_base._blk.items()}
    L = pl.cr_layers
    absp = {}
    for k, p_ in enumerate(pl.p.free):
        if pl.pos[k] is None:
            continue
        pads, cu, th = _abs(pl, k, pl.pos[k])
        absp[k] = pads
        for t in cu:
            grid.add_obstacle(t, [L[p_["side"]]], pl.cr_clr)
        for t in th:
            grid.add_obstacle(t, L, 0.0)
    conns = []
    for gi, pts in enumerate(pl.cr_eps):
        xy = []
        for k, idx, net, u in pts:
            if k >= 0:
                if k in absp:
                    xy.append(absp[k][idx] + (net,))
            else:
                pd = pl.cr_fixed[u]["pads"][idx]
                xy.append((pd[1], pd[2], net))
        for n, (a, b) in enumerate(mst_pairs(xy)):
            conns.append({"id": f"g{gi}#{n}", "net": xy[a][2], "a": xy[a][:2], "b": xy[b][:2]})
    length = sum(math.hypot(c["a"][0] - c["b"][0], c["a"][1] - c["b"][1]) for c in conns)
    gs = groups.find_groups(conns, pl.cr_pitch, reach_pitches=4.0, strict=True)
    r = corridors.place_corridors(gs, grid, {"pitch": pl.cr_pitch}, conns)
    left = [gs[i]["conns"] for i in r["left"]] if want_left else None
    return len(gs), len(r["placed"]), length, left


def room(pl, t_end, passes=2, topn=6, radius=2.0):
    ng, pl0, len0, _l = score(pl)
    st = {"groups": ng, "placed_before": pl0, "len_before": round(len0, 1), "moves": 0, "evals": 0}
    cur_pl, cur_len = pl0, len0
    npads = [len(p_["var"][0]["pads"]) for p_ in pl.p.free]
    edge = pl.ec_rects is not None
    for _ in range(passes):
        moved = 0
        _g, cur_pl, cur_len, left = score(pl, True)
        for cids in left:
            if time.time() > t_end:
                break
            owners = set()
            for cid in cids:
                owners |= {k for k, _i, _n, _u in pl.cr_eps[int(cid[1:].split("#")[0])] if k >= 0}
            if not owners:
                continue
            k = min(owners, key=lambda q: (npads[q], q))
            old = pl.pos[k]
            cx0, cy0 = pl.corner(old[1], old[2])
            pl._add(k, old, -1)
            near = (cx0 - radius, cy0 - radius, cx0 + radius, cy0 + radius)
            cands = pl._best(k, pl._net_boxes(k), None, edge, pl.nl_on, None, near, topn) or []
            best = None
            for _c, r_, i_, j_ in cands:
                if (r_, i_, j_) == old:
                    continue
                pl.pos[k] = (r_, i_, j_)
                st["evals"] += 1
                _g, pl_, ln_, _l = score(pl)
                if pl_ > cur_pl and ln_ <= len0 * LEN_TOL and (best is None or (pl_, -ln_) > (best[0], -best[1])):
                    best = (pl_, ln_, (r_, i_, j_))
                if time.time() > t_end:
                    break
            new = best[2] if best else old
            pl.pos[k] = new
            pl._add(k, new, 1)
            if best:
                cur_pl, cur_len = best[0], best[1]
                moved += 1
                st["moves"] += 1
        if not moved or time.time() > t_end:
            break
    st["placed_after"] = cur_pl
    st["len_after"] = round(cur_len, 1)
    return st
