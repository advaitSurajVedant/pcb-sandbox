"""pcb-vxz9 (placement-v13): group line-up pass. Pure python + numpy; works on a placer.Placer after refine.

lineup(pl, t_end) -> stats. For each group (router.fr_keepout.groups.find_groups) of >= MIN_CONNS
connections joining two or more parts, the free part with fewer pads tries the 4 rotations with slides of 0, +-1,
+-2 mm along the group's direction at the nearest legal cell; the pose with the fewest crossings among the group's
straight lines wins, only if the board's total crossings do not rise and HPWL stays within HPWL_TOL of the pass start.
Needs cr.setup(pl, required) first (pad keys).
"""
import time

import numpy as np

from router.fr_keepout import groups
from router.place import corridor_room as cr

MIN_CONNS = 3
HPWL_TOL = 1.05
SLIDES = (0.0, 1.0, -1.0, 2.0, -2.0)
NEAR = 0.4  # mm half-box around the wanted corner


def _cache(pl):
    return {k: cr._abs(pl, k, pl.pos[k])[0] for k in range(len(pl.p.free)) if pl.pos[k] is not None}


def _conns(pl, cache):
    """[(net, ref_a, ref_b)], ref = (k or -1, pad idx, uuid); one MST per required group."""
    out = []
    for pts in pl.cr_eps:
        xy = []
        for k, idx, net, u in pts:
            if k >= 0:
                if k in cache:
                    xy.append((cache[k][idx][0], cache[k][idx][1], net, (k, idx, u)))
            else:
                pd = pl.cr_fixed[u]["pads"][idx]
                xy.append((pd[1], pd[2], net, (-1, idx, u)))
        for a, b in cr.mst_pairs(xy):
            out.append((xy[a][2], xy[a][3], xy[b][3]))
    return out


def _xy(pl, ref, cache):
    k, idx, u = ref
    if k < 0:
        pd = pl.cr_fixed[u]["pads"][idx]
        return pd[1], pd[2]
    return cache[k][idx]


def _segs(pl, cs, cache):
    if not cs:
        return np.zeros((0, 4))
    return np.array([[*_xy(pl, a, cache), *_xy(pl, b, cache)] for _n, a, b in cs])


def _cross(A, B):
    """crossings between segment arrays A (m,4) and B (n,4), segments sharing an endpoint excluded."""
    if len(A) == 0 or len(B) == 0:
        return 0
    ax, ay, bx, by = (A[:, i][:, None] for i in range(4))
    cx, cy, dx, dy = (B[:, i][None, :] for i in range(4))

    def o(px, py, qx, qy, rx, ry):
        return (qx - px) * (ry - py) - (qy - py) * (rx - px)

    def eq(px, py, qx, qy):
        return (np.abs(px - qx) < 1e-6) & (np.abs(py - qy) < 1e-6)
    c = (o(ax, ay, bx, by, cx, cy) * o(ax, ay, bx, by, dx, dy) < 0) & (o(cx, cy, dx, dy, ax, ay) * o(cx, cy, dx, dy, bx, by) < 0)
    sh = eq(ax, ay, cx, cy) | eq(ax, ay, dx, dy) | eq(bx, by, cx, cy) | eq(bx, by, dx, dy)
    return int((c & ~sh).sum())


def _self(A):
    return _cross(A, A) // 2


def total_crossings(pl):
    cache = _cache(pl)
    cs = _conns(pl, cache)
    return _self(_segs(pl, cs, cache)), len(cs)


def lineup(pl, t_end):
    st = {"groups": 0, "cand_groups": 0, "moves": 0, "evals": 0, "cross_before": 0, "cross_after": 0}
    prob = pl.p
    npads = [len(p_["var"][0]["pads"]) for p_ in prob.free]
    edge = pl.ec_rects is not None
    hp_start = pl.hpwl()
    cache = _cache(pl)
    cs = _conns(pl, cache)
    st["cross_before"] = _self(_segs(pl, cs, cache))
    gc = [{"id": f"c{i}", "net": n, "a": _xy(pl, a, cache), "b": _xy(pl, b, cache)} for i, (n, a, b) in enumerate(cs)]
    gs = groups.find_groups(gc, pl.cr_pitch, reach_pitches=4.0, strict=True) if gc else []
    st["groups"] = len(gs)
    todo = []
    for g in gs:
        ids = [int(c[1:]) for c in g["conns"]]
        if len(ids) < MIN_CONNS:
            continue
        parts = set()
        for i in ids:
            for ref in cs[i][1:]:
                parts.add(ref[0] if ref[0] >= 0 else ref[2])
        owners = [p_ for p_ in parts if isinstance(p_, int)]
        if len(parts) < 2 or not owners:
            continue
        k = min(owners, key=lambda q: (npads[q], q))
        todo.append((k, ids, g.get("dir") or (1.0, 0.0)))
    st["cand_groups"] = len(todo)
    for k, ids, (ux, uy) in todo:
        if time.time() > t_end:
            break
        cache = _cache(pl)
        segs = _segs(pl, cs, cache)
        mine = np.array([k in (a[0], b[0]) for _n, a, b in cs])
        ing = np.zeros(len(cs), bool)
        ing[ids] = True
        if not (mine & ing).any():
            continue
        old = pl.pos[k]
        rest_all = segs[~mine]
        rest_g = segs[~mine & ing]

        def sc(pos):
            cc = dict(cache)
            cc[k] = cr._abs(pl, k, pos)[0]
            S = _segs(pl, cs, cc)
            A, Ag = S[mine], S[mine & ing]
            return _cross(Ag, rest_g) + _self(Ag), _cross(A, rest_all) + _self(A)

        base = sc(old)
        if base[0] == 0:
            continue
        pl._add(k, old, -1)
        nb = pl._net_boxes(k)
        w0, h0 = pl.hw[k][old[0]]
        cx0, cy0 = pl.corner(old[1], old[2])
        ccx, ccy = cx0 + w0 * pl.g / 2, cy0 + h0 * pl.g / 2
        best = (base, old)
        for r in range(len(prob.free[k]["var"])):
            w, h = pl.hw[k][r]
            for s in SLIDES:
                tx, ty = ccx + s * ux - w * pl.g / 2, ccy + s * uy - h * pl.g / 2
                near = (tx - NEAR, ty - NEAR, tx + NEAR, ty + NEAR)
                for _c, r_, i_, j_ in pl._best(k, nb, None, edge, pl.nl_on, r, near, 1) or []:
                    pos = (r_, i_, j_)
                    if pos == old:
                        continue
                    st["evals"] += 1
                    v = sc(pos)
                    if v[1] <= base[1] and v[0] < best[0][0]:
                        best = (v, pos)
        new = best[1]
        pl.pos[k] = new
        pl._add(k, new, 1)
        if new != old and pl.hpwl() > hp_start * HPWL_TOL:
            pl._add(k, new, -1)
            pl.pos[k] = old
            pl._add(k, old, 1)
            new = old
        if new != old:
            st["moves"] += 1
    st["cross_after"] = total_crossings(pl)[0]
    st["hpwl_ratio"] = round(pl.hpwl() / max(hp_start, 1e-9), 4)
    return st
