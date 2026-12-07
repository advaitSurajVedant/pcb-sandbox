"""E594: any-board big-parts-first generator (router/place/bigfirst.py generalised). Input is the board's own dump
(router.place.pcb_ops.dump): no part names, no board constants.
Big parts = free parts with over 8 pads on nets of 2..40 pads. chain() groups repeated footprints into units with the
part that drives them and orders the units by shared nets. candidates_any(): rows (axis H/V, 4 turns per footprint
class, order fwd/rev, swap, spacing 4 and 8 mm) for 5+ big parts; coarse spots x 4 turns for 4 or fewer."""
import math
import re
from itertools import product

from router.place.bigfirst import GAP, GRID, dims, snap


def _nat(ref):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", ref)]


def area_box(d):
    pts = [p for poly in d["area"] for p in poly]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def big_parts(d, min_pins=8, net_lo=2, net_hi=40):
    """({ref: part}, {net: pad count}) of free parts with more than min_pins pads on nets of net_lo..net_hi pads."""
    size = {}
    for p in d["parts"]:
        pads = p["var"][0]["pads"] if p["free"] else p["pads"]
        for n, _, _ in pads:
            size[n] = size.get(n, 0) + 1
    out = {}
    for p in d["parts"]:
        if p["free"] and sum(1 for n, _, _ in p["var"][0]["pads"] if net_lo <= size[n] <= net_hi) > min_pins:
            out[p["ref"]] = p
    return out, size


def fp_class(p):
    b = p["var"][0]["box"]
    return (round(b[2] - b[0], 1), round(b[3] - b[1], 1), len(p["var"][0]["pads"]))


def chain(d):
    """{'big': refs, 'units': [{'hub','sats'}] in chain order, 'cls', 'boxes'}. Hub class = the least repeated
    footprint class (ties: more pads); every other big part joins the hub it shares most nets with (a net of n pads
    weighs 1/(n-1)); units are chained greedily from an end by shared-net weight."""
    big, size = big_parts(d)
    cls = {r: fp_class(p) for r, p in big.items()}
    nets = {r: {n for n, _, _ in p["var"][0]["pads"] if 2 <= size[n] <= 40} for r, p in big.items()}

    def w(a, b):
        return sum(1.0 / (size[n] - 1) for n in nets[a] & nets[b])
    refs = sorted(big, key=_nat)
    count = {}
    for r in refs:
        count[cls[r]] = count.get(cls[r], 0) + 1
    if len(count) <= 1:
        units = [{"hub": r, "sats": []} for r in refs]
    else:
        hubcls = min(count, key=lambda c: (count[c], -c[2], c))
        units = [{"hub": r, "sats": []} for r in refs if cls[r] == hubcls]
        for r in refs:
            if cls[r] != hubcls:
                k = max(range(len(units)), key=lambda i: (round(w(r, units[i]["hub"]), 9), -i))
                units[k]["sats"].append(r)
    members = [[u["hub"]] + u["sats"] for u in units]

    def uw(i, j):
        return sum(w(a, b) for a in members[i] for b in members[j])
    n = len(units)
    if n > 2:
        deg = [sum(uw(i, j) for j in range(n) if j != i) for i in range(n)]
        cur = min(range(n), key=lambda i: (round(deg[i], 9), i))
        order, left = [cur], set(range(n)) - {cur}
        while left:
            cur = max(sorted(left), key=lambda j: (round(uw(order[-1], j), 9), -j))
            order.append(cur)
            left.discard(cur)
        units = [units[i] for i in order]
    return {"big": refs, "units": units, "cls": cls, "boxes": {r: big[r]["var"][0]["box"] for r in refs},
            "vars": {r: [v["box"] for v in big[r]["var"]] for r in refs}, "rot0": {r: big[r]["rot0"] for r in refs}}


def rbox(ch, ref, turn):
    """courtyard box (relative to the part origin) when the part is turned to `turn` degrees."""
    vs = ch["vars"][ref]
    return vs[int(round((turn - ch["rot0"][ref]) / 90)) % len(vs)]


def centred(ch, ref, turn, cx, cy, snap_grid):
    """pose (x, y, turn) that puts the turned courtyard's centre at (cx, cy); the origin is snapped, not the centre."""
    b = rbox(ch, ref, turn)
    return (snap(cx - (b[0] + b[2]) / 2, snap_grid), snap(cy - (b[1] + b[3]) / 2, snap_grid), float(turn))


def poses_any(ch, p, centre, snap_grid=GRID):
    """p = {axis 'H'/'V', rot {class: turn}, order, swap, sep, gap}. Each unit is a line along the axis: satellites
    (half before, half after the hub; swap reverses them), hub at the line's centre, sep mm between neighbours; units
    stacked across the axis in chain order (rev = reversed), centred on `centre`. Returns {ref: (x, y, rot)}."""
    H = p["axis"] == "H"
    units = list(ch["units"])
    if p["order"] == "rev":
        units.reverse()

    def ext(r):
        b = rbox(ch, r, p["rot"][ch["cls"][r]])
        w, h = b[2] - b[0], b[3] - b[1]
        return (w, h) if H else (h, w)       # (along, across)
    pitch = max(ext(r)[1] for u in units for r in [u["hub"]] + u["sats"]) + p["gap"]
    out = {}
    for i, u in enumerate(units):
        sats = list(reversed(u["sats"])) if p["swap"] else list(u["sats"])
        nb = (len(sats) + 1) // 2
        before, after = sats[:nb], sats[nb:]
        t = (i - (len(units) - 1) / 2) * pitch
        along = {u["hub"]: 0.0}
        pos = -ext(u["hub"])[0] / 2
        for r in reversed(before):
            pos -= p["sep"] + ext(r)[0]
            along[r] = pos + ext(r)[0] / 2
        pos = ext(u["hub"])[0] / 2
        for r in after:
            pos += p["sep"]
            along[r] = pos + ext(r)[0] / 2
            pos += ext(r)[0]
        for r, a in along.items():
            x, y = (centre[0] + a, centre[1] + t) if H else (centre[0] + t, centre[1] + a)
            out[r] = centred(ch, r, p["rot"][ch["cls"][r]], x, y, snap_grid)
    return out


def pre_legal(d, ch, poses, clr=0.3):
    """cheap legality of the big parts alone: inside the outline (edge clearance), clear of each other and of the fixed
    parts' pad extents. The real P0 check runs on the filled layout."""
    x0, y0, x1, y1 = area_box(d)
    e = d.get("edge_clr", 0.3)
    rs = {}
    for r, q in poses.items():
        b = rbox(ch, r, q[2])
        rs[r] = (q[0] + b[0], q[1] + b[1], q[0] + b[2], q[1] + b[3])
    if any(a[0] < x0 + e or a[1] < y0 + e or a[2] > x1 - e or a[3] > y1 - e for a in rs.values()):
        return False

    def hit(a, b):
        return a[0] < b[2] + clr and b[0] < a[2] + clr and a[1] < b[3] + clr and b[1] < a[3] + clr
    ks = sorted(rs)
    if any(hit(rs[a], rs[b]) for i, a in enumerate(ks) for b in ks[i + 1:]):
        return False
    for p in d["parts"]:
        if p["free"] or not p["pads"]:
            continue
        xs = [q[1] for q in p["pads"]]
        ys = [q[2] for q in p["pads"]]
        fb = (min(xs), min(ys), max(xs), max(ys))     # fixed parts' pad coordinates are absolute
        if any(hit(a, fb) for a in rs.values()):
            return False
    return True


def _spread(total, cap):
    if total <= cap:
        return list(range(total))
    step = max(1, total // cap)
    while math.gcd(step, total) != 1:
        step += 1
    return [(j * step) % total for j in range(cap)]


def candidates_any(d, ours=None, seps=(4.0, 8.0), gap=GAP, cap=64):
    """[{'params', 'poses': {ref: (x, y, rot)}}] with distinct poses. ours = {ref: (x, y)} of our own layout, used only
    to keep a big part on the board edge it sits on (spots mode)."""
    ch = chain(d)
    x0, y0, x1, y1 = area_box(d)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2)
    refs = ch["big"]
    res, seen = [], set()

    def add(params, poses):
        key = tuple(sorted((r, round(v[0], 2), round(v[1], 2), v[2]) for r, v in poses.items()))
        if key not in seen:
            seen.add(key)
            res.append({"params": params, "poses": poses})
    if not refs:
        return res
    if len(refs) <= 4:
        cells = [(i, j) for j in range(3) for i in range(3)]

        def keep_edge(r):
            """cells on the board side(s) the part touches in our layout (ours = {ref: (x, y, rot)})."""
            if not ours or r not in ours:
                return cells
            b = rbox(ch, r, ours[r][2])
            ox, oy = ours[r][0], ours[r][1]
            e = 3.0
            want = []
            if ox + b[0] - x0 < e:
                want.append(lambda c: c[0] == 0)
            if x1 - (ox + b[2]) < e:
                want.append(lambda c: c[0] == 2)
            if oy + b[1] - y0 < e:
                want.append(lambda c: c[1] == 0)
            if y1 - (oy + b[3]) < e:
                want.append(lambda c: c[1] == 2)
            return [c for c in cells if all(f(c) for f in want)] or cells

        def enum(allowed):
            opts = [[(c, t) for c in allowed[r] for t in (0, 90, 180, 270)] for r in refs]
            total = 1
            for o in opts:
                total *= len(o)
            out = []
            for idx in range(total):
                pick, k = [], idx
                for o in opts:
                    pick.append(o[k % len(o)])
                    k //= len(o)
                poses = {}
                for r, (c, t) in zip(refs, pick):
                    x = x0 + (c[0] + 0.5) / 3 * (x1 - x0)
                    y = y0 + (c[1] + 0.5) / 3 * (y1 - y0)
                    b = rbox(ch, r, t)       # a spot too near the edge for this part is pulled in until the part fits
                    hw, hh, m = (b[2] - b[0]) / 2, (b[3] - b[1]) / 2, d.get("edge_clr", 0.3) + 0.5
                    if x1 - x0 > 2 * (hw + m) and y1 - y0 > 2 * (hh + m):
                        x = min(max(x, x0 + m + hw), x1 - m - hw)
                        y = min(max(y, y0 + m + hh), y1 - m - hh)
                    poses[r] = centred(ch, r, t, x, y, GRID)
                if pre_legal(d, ch, poses):
                    out.append(({"mode": "spots", "pick": [[list(c), t] for c, t in pick]}, poses))
            return out
        pref = enum({r: keep_edge(r) for r in refs})
        keys = {tuple(sorted(pp.items())) for _, pp in pref}
        picked = [pref[j] for j in _spread(len(pref), cap)]
        if len(picked) < 8:      # too few with the edges kept: add the unrestricted ones, marked
            for par, pp in enum({r: cells for r in refs}):
                if tuple(sorted(pp.items())) not in keys and len(picked) < cap:
                    par["edge_relaxed"] = True
                    picked.append((par, pp))
        for par, pp in picked:
            add(par, pp)
        return res
    classes = sorted(set(ch["cls"].values()))
    for axis, turns, order, swap, sep in product("HV", product((0, 90, 180, 270), repeat=len(classes)),
                                                  ("fwd", "rev"), (0, 1), seps):
        p = {"axis": axis, "rot": dict(zip(classes, turns)), "order": order, "swap": swap, "sep": sep, "gap": gap}
        add({"mode": "rows", "axis": axis, "turns": list(turns), "order": order, "swap": swap, "sep": sep, "gap": gap},
            poses_any(ch, p, centre))
    return res
