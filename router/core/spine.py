"""E239 (default off): spine planner. Per bus one exact centreline (fine grid A*, both layers) with room for its n lanes, a
via row where it changes layer; lanes = offsets of the spine. Output: plan.json for router/e237_trace.py (same format as
router/e237_plan.py, each wire its own one-wire bundle tagged with its bus, dpts = exact points (x, y, layer index)).
Does not read the designer's copper. usage: python3 router/core/spine.py <dir with plain_input.kicad_pcb> <bus plan.json> <out dir>"""
import heapq
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from router.core import plan as P  # noqa: E402

T0 = time.time()
RES = 0.1
CLR, W, VIA_D, EDGE = 0.254, 0.2032, 1.08, 0.3
PITCH = W + CLR + 0.003          # lane pitch 0.4572
VP = VIA_D + CLR + 0.05           # via row pitch
VIA_COST = 6.0                    # mm of wire a layer change is worth
FUNNEL = 4.0                      # mm round each end where only a single wire's room is needed
MARG = 0.08                       # grid rounding margin (cell centres are up to 0.07 mm off)
ATT = 6                           # E240: plan attempts per bus (each bans the spots the laid ribbon failed at)
BANR = 0.9                        # mm radius of a ban round a failed spot
CHECK = True
ESC_LIST = (1.6, 2.6, 3.6, 4.6, 5.6, 7.0)   # straight-out lengths tried (clear a pad row before the taper)
TAPER_F = (1.0, 1.4, 1.9, 2.6, 3.6, 5.0)  # taper length factors tried (45 degrees = 1.0)
FAN = 4.0                         # mm over which lanes go from lane pitch to via pitch before / after a row


def raster(b, nets_own, x0, y0, nx, ny):
    """-> per layer bool obstacle rasters (copper of other nets and own-bus-free), cells RES"""
    M = [np.zeros((nx, ny), bool), np.zeros((nx, ny), bool)]
    T = [np.zeros((nx, ny), bool), np.zeros((nx, ny), bool)]   # centre lines of tracks (dilated later)
    V = np.zeros((nx, ny), bool)
    TW = {}
    Hc = np.zeros((nx, ny), bool)   # drill centres (all pads: a hole is copper-free but needs hole clearance)
    hr = 0.0
    names = b["nets"]
    ix = lambda x: int(round((x - x0) / RES))   # noqa: E731
    iy = lambda y: int(round((y - y0) / RES))   # noqa: E731
    for p in b["pads"]:
        x, y, pw, ph, pa, shape, mask, net = p[:8]
        if p[8] and names[net] not in nets_own:
            r_ = p[8] / 2 + 0.05
            a_, c_ = max(ix(x - r_), 0), min(ix(x + r_) + 1, nx)
            d_, e_ = max(iy(y - r_), 0), min(iy(y + r_) + 1, ny)
            if a_ < c_ and d_ < e_:
                gx = x0 + np.arange(a_, c_)[:, None] * RES
                gy = y0 + np.arange(d_, e_)[None, :] * RES
                Hc[a_:c_, d_:e_] |= (gx - x) ** 2 + (gy - y) ** 2 <= r_ ** 2
        if names[net] in nets_own:
            continue
        if abs(math.sin(math.radians(pa))) > 0.7:
            pw, ph = ph, pw
        a, c = max(ix(x - pw / 2), 0), min(ix(x + pw / 2) + 1, nx)
        d, e = max(iy(y - ph / 2), 0), min(iy(y + ph / 2) + 1, ny)
        for li in (0, 1):
            if mask >> li & 1:
                M[li][a:c, d:e] = True
    for t in b["tracks"]:
        if names[t[6]] in nets_own:
            continue
        m = max(int(math.hypot(t[2] - t[0], t[3] - t[1]) / (RES / 2)), 1)
        for q in range(m + 1):
            i, j = ix(t[0] + (t[2] - t[0]) * q / m), iy(t[1] + (t[3] - t[1]) * q / m)
            if 0 <= i < nx and 0 <= j < ny:
                T[t[5]][i, j] = True
                if t[4] > W + 0.01:   # wider track: its own raster, dilated by its own half width (E240)
                    TW.setdefault((t[5], round(t[4], 2)), np.zeros((nx, ny), bool))[i, j] = True
    for v in b["vias"]:
        i, j = ix(v[0]), iy(v[1])
        if 0 <= i < nx and 0 <= j < ny:
            V[i, j] = True
    out = []
    for li in (0, 1):
        m = M[li] | (ndimage.distance_transform_edt(~T[li]) * RES <= W / 2) if T[li].any() else M[li]
        for (tl_, tw_), tr_ in TW.items():
            if tl_ == li:
                m = m | (ndimage.distance_transform_edt(~tr_) * RES <= tw_ / 2)
        m = m | Hc
        if V.any():
            m = m | (ndimage.distance_transform_edt(~V) * RES <= VIA_D / 2)
        out.append(m)
    return out


def dist_fields(b, own, x0, y0, nx, ny, extra=None):
    """per layer: distance (mm) from each cell to the nearest other copper or the board edge"""
    obs = raster(b, own, x0, y0, nx, ny)
    if extra is not None:   # lanes and vias of buses planned before this one
        for li in (0, 1):
            if extra[0][li].any():
                obs[li] = obs[li] | (ndimage.distance_transform_edt(~extra[0][li]) * RES <= W / 2)
            if extra[1].any():
                obs[li] = obs[li] | (ndimage.distance_transform_edt(~extra[1]) * RES <= VIA_D / 2)
    xs = x0 + np.arange(nx) * RES
    ys = y0 + np.arange(ny) * RES
    edge = np.hypot(np.minimum(xs - x0, (x0 + (nx - 1) * RES) - xs)[:, None] * 0 + 1e3, 0)  # placeholder
    bx0, by0, bx1, by1 = b["bbox"]
    dx = np.minimum(xs - bx0, bx1 - xs)[:, None]
    dy = np.minimum(ys - by0, by1 - ys)[None, :]
    dedge = np.minimum(dx, dy) - (EDGE - CLR)   # edge needs 0.3 where copper needs 0.254
    del edge
    out = []
    for li in (0, 1):
        d = ndimage.distance_transform_edt(~obs[li]) * RES if obs[li].any() else np.full((nx, ny), 1e3)
        out.append(np.minimum(d, dedge))
    return out


def smooth(path, ok):
    """greedy line-of-sight shortening of a same-layer point list; ok(x, y) -> bool"""
    def los(a, c):
        m = max(int(math.dist(a, c) / 0.1), 1)
        return all(ok(a[0] + (c[0] - a[0]) * q / m, a[1] + (c[1] - a[1]) * q / m) for q in range(m + 1))
    out, i = [path[0]], 0
    while i < len(path) - 1:
        j = len(path) - 1
        while j > i + 1 and not los(path[i], path[j]):
            j -= 1
        out.append(path[j])
        i = j
    return out


def spine_search(D, x0, y0, nx, ny, hw, rowhw, s, g, slay, glay, funnel_pts, halfp=()):
    """A* over (layer, i, j). hw: half width the spine needs (centre line clear of copper by hw + CLR), rowhw: same for a via row.
    s, g: (x, y); slay, glay: allowed layers. -> list of (x, y, layer) with a duplicate xy at a layer change, or (None, why)"""
    thr = hw + CLR + MARG
    vthr = max(rowhw, VIA_D / 2) + CLR + MARG
    thr1 = W / 2 + CLR + MARG
    cs = (int(round((s[0] - x0) / RES)), int(round((s[1] - y0) / RES)))
    cg = (int(round((g[0] - x0) / RES)), int(round((g[1] - y0) / RES)))
    fun = np.zeros((nx, ny), bool)
    for (fx, fy) in funnel_pts:
        i0, j0, r = int(round((fx - x0) / RES)), int(round((fy - y0) / RES)), int(FUNNEL / RES)
        fun[max(i0 - r, 0):i0 + r + 1, max(j0 - r, 0):j0 + r + 1] = True
    for (hp, hd) in halfp:   # nothing behind the line through hp (normal hd) near it: the bus leaves its pins, it does not turn back
        r = int(FUNNEL * 2.5 / RES)
        i0, j0 = int(round((hp[0] - x0) / RES)), int(round((hp[1] - y0) / RES))
        a0, a1, b0, b1 = max(i0 - r, 0), min(i0 + r + 1, nx), max(j0 - r, 0), min(j0 + r + 1, ny)
        gx = x0 + np.arange(a0, a1)[:, None] * RES - hp[0]
        gy = y0 + np.arange(b0, b1)[None, :] * RES - hp[1]
        D = [d.copy() for d in D]
        for d in D:
            d[a0:a1, b0:b1][(gx * hd[0] + gy * hd[1]) < -0.05] = -1.0
    free = [(D[li] > thr) | (fun & (D[li] > thr1)) for li in (0, 1)]
    vfree = (D[0] > vthr) & (D[1] > vthr) & ~fun
    pq, best, prev = [], {}, {}
    for li in slay:
        best[(li, *cs)] = 0.0
        heapq.heappush(pq, (math.dist(cs, cg) * RES, 0.0, (li, *cs)))
    goal = None
    nbr = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    nexp = 0
    while pq:
        f, gc, u = heapq.heappop(pq)
        if gc > best.get(u, 1e18):
            continue
        nexp += 1
        if nexp > 1500000:
            return None, "search limit"
        li, i, j = u
        if (i, j) == cg and li in glay:
            goal = u
            break
        for di, dj in nbr:
            a, c = i + di, j + dj
            if 0 <= a < nx and 0 <= c < ny and free[li][a, c]:
                v = (li, a, c)
                nc = gc + (RES * (1.4142 if di and dj else 1.0))
                if nc < best.get(v, 1e18):
                    best[v], prev[v] = nc, u
                    heapq.heappush(pq, (nc + math.hypot(a - cg[0], c - cg[1]) * RES, nc, v))
        if vfree[i, j] and free[1 - li][i, j]:
            v = (1 - li, i, j)
            nc = gc + VIA_COST
            if nc < best.get(v, 1e18):
                best[v], prev[v] = nc, u
                heapq.heappush(pq, (nc + math.hypot(i - cg[0], j - cg[1]) * RES, nc, v))
    if goal is None:
        return None, "no room"
    cells, u = [goal], goal
    while u in prev:
        u = prev[u]
        cells.append(u)
    cells.reverse()
    # split into same-layer runs, smooth each on its own layer
    runs, cur = [], [cells[0]]
    for c in cells[1:]:
        if c[0] != cur[-1][0]:
            runs.append(cur)
            cur = [c]
        else:
            cur.append(c)
    runs.append(cur)
    pts = []
    for r in runs:
        li = r[0][0]
        xy = [(x0 + c[1] * RES, y0 + c[2] * RES) for c in r]
        dd = D[li]

        def ok(x, y, li=li, dd=dd):
            i, j = int(round((x - x0) / RES)), int(round((y - y0) / RES))
            return 0 <= i < nx and 0 <= j < ny and bool(free[li][i, j])
        pts += [(x, y, li) for x, y in smooth(xy, ok)]
    pts[0] = (s[0], s[1], pts[0][2]) if True else pts[0]
    pts[-1] = (g[0], g[1], pts[-1][2])
    return pts, "ok"


def check_lanes(D, lanes_pts, x0, y0, nx, ny):
    """E240 whole laid ribbon test: lanes_pts = list of dpts [(x, y, layer)] (vias = duplicate xy, layer change).
    -> list of (x, y, layer, kind) violations: 'wire' (other copper, pads, drills, earlier lanes), 'via', 'self' (two lanes of this bus)"""
    bad = []
    thr = W / 2 + CLR - 0.01
    seen = set()
    for ln in lanes_pts:
        for u, v in zip(ln, ln[1:]):
            if abs(u[0] - v[0]) < 1e-9 and abs(u[1] - v[1]) < 1e-9:
                i, j = int(round((u[0] - x0) / RES)), int(round((u[1] - y0) / RES))
                for li in (0, 1):
                    if 0 <= i < nx and 0 <= j < ny and D[li][i, j] < VIA_D / 2 + CLR - 0.02:
                        bad.append((u[0], u[1], li, "via"))
                continue
            m = max(int(math.dist(u[:2], v[:2]) / 0.05), 1)
            for q in range(m + 1):
                x, y = u[0] + (v[0] - u[0]) * q / m, u[1] + (v[1] - u[1]) * q / m
                i, j = int(round((x - x0) / RES)), int(round((y - y0) / RES))
                if 0 <= i < nx and 0 <= j < ny and D[u[2]][i, j] < thr:
                    key = (u[2], i // 5, j // 5)
                    if key not in seen:
                        seen.add(key)
                        bad.append((x, y, u[2], "wire"))
    samp = []
    for k, ln in enumerate(lanes_pts):
        for u, v in zip(ln, ln[1:]):
            if abs(u[0] - v[0]) < 1e-9 and abs(u[1] - v[1]) < 1e-9:
                continue
            m = max(int(math.dist(u[:2], v[:2]) / 0.1), 1)
            for q in range(m + 1):
                samp.append((k, u[2], u[0] + (v[0] - u[0]) * q / m, u[1] + (v[1] - u[1]) * q / m))
    if samp:
        A = np.array([(a[2], a[3]) for a in samp])
        K = np.array([a[0] for a in samp])
        L = np.array([a[1] for a in samp])
        for k in range(len(lanes_pts)):
            for li in (0, 1):
                a = A[(K == k) & (L == li)]
                o = A[(K != k) & (L == li)]
                if len(a) == 0 or len(o) == 0:
                    continue
                for ch in range(0, len(a), 400):
                    c_ = a[ch:ch + 400]
                    d = np.hypot(c_[:, None, 0] - o[None, :, 0], c_[:, None, 1] - o[None, :, 1]).min(1)
                    # lanes legitimately converge at their own pads (pitch of the pads may be < lane pitch): ignore the first/last 1.2 mm
                    for idx in np.nonzero(d < W + CLR - 0.02)[0][:3]:
                        bad.append((c_[idx][0], c_[idx][1], li, "self"))
    return bad


ESC = 1.6    # mm: each wire leaves its pad straight out for this far (clears the pad row)
LEAD = 3.0   # mm: a bus leaves its pin row straight away from it for this far


def _leave(es, c, D, x0, y0, res):
    """unit vector a bus leaves its pin row along: perpendicular to the row, to the freer side (single pin: the freer of 4)"""
    e = np.array(es, float)
    if len(e) > 1:
        u = np.linalg.svd(e - e.mean(0))[2][0]
        cands = [np.array([-u[1], u[0]]), np.array([u[1], -u[0]])]
    else:
        cands = [np.array(v, float) for v in ((1, 0), (-1, 0), (0, 1), (0, -1))]

    def room(v):
        i, j = int(round((c[0] + v[0] * 3.0 - x0) / res)), int(round((c[1] + v[1] * 3.0 - y0) / res))
        i, j = min(max(i, 0), D[0].shape[0] - 1), min(max(j, 0), D[0].shape[1] - 1)
        return max(D[0][i, j], D[1][i, j])
    return [tuple(v) for v in sorted(cands, key=room, reverse=True)][:2]


def _trim(pts, ca_, cb_):
    """spine without its first ca_ mm and last cb_ mm (cut points interpolated)"""
    def cut(p, d):
        a = 0.0
        for k, (u, v) in enumerate(zip(p, p[1:])):
            L = math.dist(u[:2], v[:2])
            if a + L >= d and L > 1e-9 and u[2] == v[2]:
                f = (d - a) / L
                return [(u[0] + (v[0] - u[0]) * f, u[1] + (v[1] - u[1]) * f, u[2])] + list(p[k + 1:])
            a += L
        return list(p[-2:])
    q = cut(pts, ca_)
    q = cut(q[::-1], cb_)[::-1]
    return q


def _far(pts, i, d):
    """the spine point about d mm along from point i (or its last point)"""
    a = 0.0
    for p, q in zip(pts[i:], pts[i + 1:]):
        a += math.dist(p[:2], q[:2])
        if a >= d:
            return q[:2]
    return pts[-1][:2]


def offset_lanes(spine, n, ends_a, ends_b, order):
    """lane k of n (k = lateral index) -> dpts [(x, y, layer)]: spine offset by (k - (n-1)/2) * pitch, via rows fanned to VP"""
    # drop doubles and tiny steps
    pts = [spine[0]]
    for q in spine[1:]:
        if math.dist(q[:2], pts[-1][:2]) > 1e-6 or q[2] != pts[-1][2]:
            pts.append(q)
    xy = [(q[0], q[1]) for q in pts]
    lanes = []
    for k in range(n):
        off0 = (k - (n - 1) / 2)
        out = []
        for idx, q in enumerate(pts):
            # direction at vertex: bisector of in and out directions (skipping zero-length via steps)
            prv = next((xy[m] for m in range(idx - 1, -1, -1) if math.dist(xy[m], xy[idx]) > 1e-6), None)
            nxt = next((xy[m] for m in range(idx + 1, len(xy)) if math.dist(xy[m], xy[idx]) > 1e-6), None)
            d1 = np.array(xy[idx]) - np.array(prv) if prv else np.array(nxt) - np.array(xy[idx])
            d2 = np.array(nxt) - np.array(xy[idx]) if nxt else d1
            d1, d2 = d1 / (np.linalg.norm(d1) + 1e-12), d2 / (np.linalg.norm(d2) + 1e-12)
            t = d1 + d2
            t = t / (np.linalg.norm(t) + 1e-12)
            nrm = np.array([-t[1], t[0]])
            cosh = max(float(np.dot(d1, t)), 0.5)
            at_via = (idx + 1 < len(pts) and pts[idx + 1][2] != q[2] and math.dist(xy[idx], xy[idx + 1]) < 1e-6) or \
                     (idx > 0 and pts[idx - 1][2] != q[2] and math.dist(xy[idx], xy[idx - 1]) < 1e-6)
            o = off0 * (VP if at_via else PITCH) / cosh
            out.append((q[0] + nrm[0] * o, q[1] + nrm[1] * o, q[2], at_via, t))
        # fan: extra point FAN mm before / after each via, at lane pitch, so the change pitch -> VP is gradual
        res = []
        for idx, (x, y, li, av, t) in enumerate(out):
            if av and (idx + 1 < len(out) and out[idx + 1][2] != li):
                # arriving at via: previous point along incoming direction
                if idx > 0:
                    px, py = out[idx - 1][0], out[idx - 1][1]
                    L = math.hypot(x - px, y - py)
                    if L > 1e-6:
                        f = min(FAN, L * 0.8) / L
                        qx, qy = x + (px - x) * f, y + (py - y) * f
                        nrm = np.array([-t[1], t[0]])
                        o = off0 * PITCH - off0 * VP
                        res.append((qx + 0 * nrm[0], qy, li))
                        res[-1] = (qx, qy, li)
            res.append((x, y, li))
            if av and idx > 0 and out[idx - 1][2] != li and idx + 1 < len(out):
                nx_, ny_ = out[idx + 1][0], out[idx + 1][1]
                L = math.hypot(nx_ - x, ny_ - y)
                if L > 1e-6:
                    f = min(FAN, L * 0.8) / L
                    res.append((x + (nx_ - x) * f, y + (ny_ - y) * f, li))
        lanes.append(res)
    return lanes


def cells_plan(pts, grid, layers, n=1):
    """cell chain + via rows for a dpts list (guided.py wants a plan that is not None)"""
    cells = []
    for q in pts:
        c = (min(max(int((q[0] - grid["x0"]) / grid["cell_mm"]), 0), grid["nx"] - 1),
             min(max(int((q[1] - grid["y0"]) / grid["cell_mm"]), 0), grid["ny"] - 1), q[2])
        if not cells or cells[-1] != c:
            cells.append(c)
    stretches, rows, cur = [], [], [cells[0]]
    for s, t in zip(cells, cells[1:]):
        if t[2] != s[2]:
            stretches.append({"layer": layers[cur[0][2]], "cells": [[c[0], c[1]] for c in cur]})
            cx, cy = grid["x0"] + (s[0] + .5) * grid["cell_mm"], grid["y0"] + (s[1] + .5) * grid["cell_mm"]
            rows.append({"cell": [s[0], s[1]], "xy": [round(cx, 2), round(cy, 2)], "from": layers[s[2]], "to": layers[t[2]],
                         "vias": n, "along": [0, 0]})
            cur = [t]
        else:
            cur.append(t)
    stretches.append({"layer": layers[cur[0][2]], "cells": [[c[0], c[1]] for c in cur]})
    return {"stretches": stretches, "via_rows": rows}


def taper_layers(D, c, es, dirv, Lg, order, x0, y0, nx, ny):
    """E240: layers (0/1) on which every pin's wire can go pin -> ESC straight out -> its ribbon entry lane (ribbon entry Lg from c
    along dirv), with room (W/2 + CLR) on the exact obstacle field D"""
    n = len(es)
    nrm = np.array([-dirv[1], dirv[0]])
    ok = []

    def clear(li, u, v):
        m = max(int(np.linalg.norm(v - u) / 0.05), 1)
        for q in range(m + 1):
            x, y = u + (v - u) * q / m
            ii, jj = int(round((x - x0) / RES)), int(round((y - y0) / RES))
            if not (0 <= ii < nx and 0 <= jj < ny) or D[li][ii, jj] < W / 2 + CLR - 0.01:
                return False
        return True
    for li in (0, 1):
        good = True
        for k, i in enumerate(order):
            e = np.array(es[i])
            p1 = e + dirv * ESC
            p2 = np.array(c) + dirv * Lg + nrm * (k - (n - 1) / 2) * PITCH
            if not (clear(li, p1, p2) and clear(li, e + dirv * 0.6, p1)):
                good = False
                break
        if good:
            ok.append(li)
    return ok


def run(inp, planf, out):
    A = P._autopsy()
    b = A.parse_board(Path(inp))
    src = json.loads(Path(planf).read_text())
    bd = src["bundles"]
    x0, y0, x1, y1 = b["bbox"]
    nx, ny = int(math.ceil((x1 - x0) / RES)) + 1, int(math.ceil((y1 - y0) / RES)) + 1
    extra = ([np.zeros((nx, ny), bool), np.zeros((nx, ny), bool)], np.zeros((nx, ny), bool))
    groups = {}
    for k, w in enumerate(bd):
        groups.setdefault(w["bundle"] if w["bundle"] is not None else ("s", k), []).append(k)
    report = []
    padmask = {}
    for p in b["pads"]:
        padmask[(round(p[0], 2), round(p[1], 2))] = p[6]
    import os
    only = os.environ.get("E240_ONLY")
    for gk, idxs in groups.items():
        if only and str(gk) not in only.split(","):
            continue
        ws = [bd[k] for k in idxs]
        n = len(ws)
        own = {w["nets"][0] for w in ws}
        ea = [tuple(w["ends_a"][0]) for w in ws]
        eb = [tuple(w["ends_b"][0]) for w in ws]
        ca = (sum(e[0] for e in ea) / n, sum(e[1] for e in ea) / n)
        cb = (sum(e[0] for e in eb) / n, sum(e[1] for e in eb) / n)
        D = dist_fields(b, own, x0, y0, nx, ny, extra)
        hw = (n - 1) * PITCH / 2 + W / 2
        rowhw = (n - 1) * VP / 2 + VIA_D / 2
        sl = [li for li in (0, 1) if all(padmask.get((round(e[0], 2), round(e[1], 2)), 3) >> li & 1 for e in ea)]
        gl = [li for li in (0, 1) if all(padmask.get((round(e[0], 2), round(e[1], 2)), 3) >> li & 1 for e in eb)]
        cand_a, cand_b = _leave(ea, ca, D, x0, y0, RES), _leave(eb, cb, D, x0, y0, RES)
        spread = max([math.dist(e, ca) for e in ea] + [math.dist(e, cb) for e in eb])
        global FUNNEL, ESC
        la = 3.0
        FUNNEL = la + 1.0
        D0, bans, rep_att = D, [], []
        for att in range(ATT):
            D = [d.copy() for d in D0]
            for (bx_, by_, bl_, br_) in bans:
                i0_, j0_, r_ = int(round((bx_ - x0) / RES)), int(round((by_ - y0) / RES)), int(br_ / RES)
                a_, c_ = max(i0_ - r_, 0), min(i0_ + r_ + 1, nx)
                d_, e_ = max(j0_ - r_, 0), min(j0_ + r_ + 1, ny)
                gx_ = (np.arange(a_, c_)[:, None] - i0_) * RES
                gy_ = (np.arange(d_, e_)[None, :] - j0_) * RES
                msk = gx_ ** 2 + gy_ ** 2 <= br_ ** 2
                for li_ in ((bl_,) if bl_ in (0, 1) else (0, 1)):
                    D[li_][a_:c_, d_:e_][msk] = -1.0
            pts, why, bestlen = None, "no room", 1e18
            cr_ = lambda t, e, c: t[0] * (e[1] - c[1]) - t[1] * (e[0] - c[0])   # noqa: E731
            for pa_dir in cand_a:
                for pb_dir in cand_b:
                    oa_ = sorted(range(n), key=lambda i: cr_(np.array(pa_dir), ea[i], ca))
                    ob2_ = sorted(range(n), key=lambda i: cr_(-np.array(pb_dir), eb[i], cb))
                    ta = tb = None
                    for esc_ in ESC_LIST:
                        ESC = esc_
                        ta = tb = None
                        for fx in TAPER_F:
                            La = ESC + max(spread - hw + W / 2, 0.0) * fx + 0.3
                            r_ = taper_layers(D, ca, ea, np.array(pa_dir), La, oa_, x0, y0, nx, ny)
                            if set(r_).intersection(sl):
                                ta = (La, [li for li in r_ if li in sl])
                                break
                        for fx in TAPER_F:
                            Lb = ESC + max(spread - hw + W / 2, 0.0) * fx + 0.3
                            r_ = taper_layers(D, cb, eb, np.array(pb_dir), Lb, ob2_[::-1], x0, y0, nx, ny)
                            if set(r_).intersection(gl):
                                tb = (Lb, [li for li in r_ if li in gl])
                                break
                        if ta is not None and tb is not None:
                            break
                    if ta is None or tb is None:
                        why = "taper blocked"
                        continue
                    esc_used = ESC
                    sa = (ca[0] + pa_dir[0] * ta[0], ca[1] + pa_dir[1] * ta[0])
                    sb = (cb[0] + pb_dir[0] * tb[0], cb[1] + pb_dir[1] * tb[0])
                    q, w_ = spine_search(D, x0, y0, nx, ny, hw, rowhw, sa, sb, ta[1], tb[1], [], [(sa, pa_dir), (sb, pb_dir)])
                    if q is not None:
                        L_ = (0 if oa_ == ob2_ else 1000.0) + sum(math.dist(u[:2], v[:2]) for u, v in zip(q, q[1:])) + VIA_COST * sum(u[2] != v[2] for u, v in zip(q, q[1:]))
                        if L_ < bestlen:
                            bestlen, pts, why, bd_ = L_, q, w_, (pa_dir, pb_dir, ta[0], tb[0], esc_used)
                    elif pts is None:
                        why = w_
            if pts is not None:
                pa_dir, pb_dir, La_, Lb_, ESC = bd_
            rep = dict(bus=str(gk), n=n, nets=[w["nets"][0] for w in ws], why=why)
            if pts is None:
                report.append(rep)
                for k in idxs:
                    bd[k]["dpts"], bd[k]["plan"] = None, None
                break
            t0 = np.array(pa_dir)
            t1 = -np.array(pb_dir)
            cross = lambda t, e, c: t[0] * (e[1] - c[1]) - t[1] * (e[0] - c[0])   # noqa: E731
            oa = sorted(range(n), key=lambda i: cross(t0, ea[i], ca))
            ob_ = sorted(range(n), key=lambda i: cross(t1, eb[i], cb))
            tpts = pts
            lanes = offset_lanes(tpts, n, ea, eb, oa)
            if pts is None:
                break
            dl = []
            for lane_k, i in enumerate(oa):
                ln = lanes[lane_k]
                dl.append([(ea[i][0], ea[i][1], ln[0][2]), (ea[i][0] + pa_dir[0] * ESC, ea[i][1] + pa_dir[1] * ESC, ln[0][2])] + list(ln)
                           + [(eb[i][0] + pb_dir[0] * ESC, eb[i][1] + pb_dir[1] * ESC, ln[-1][2]), (eb[i][0], eb[i][1], ln[-1][2])])
            bad = check_lanes(D0, dl, x0, y0, nx, ny) if CHECK else []
            rep_att.append(len(bad))
            if att == 0 and bad:
                import collections
                print("  kinds", dict(collections.Counter(k_[3] for k_ in bad)), "wire-only first/last", [(round(a_, 1), round(c_, 1)) for a_, c_, l_, k_ in bad if k_ == 'wire'][::8], flush=True)
                print("  badpos", [(round(a_, 1), round(c_, 1), l_, k_) for a_, c_, l_, k_ in bad[:12]], "ends", [tuple(round(v, 1) for v in e) for e in ea[:2]], [tuple(round(v, 1) for v in e) for e in eb[:2]], flush=True)
            if att > 0 and len(bad) >= rep_att[-2]:
                break   # no fewer violations than the last round: stop (no progress)
            print("bus", gk, "n", n, "att", att, "bad", len(bad), sorted({k_[3] for k_ in bad}), round(time.time() - T0, 1), flush=True)
            if not bad or att == ATT - 1:
                break
            for (bx_, by_, bl_, kind_) in bad[:40]:
                bans.append((bx_, by_, -1 if kind_ == 'via' else bl_, BANR))
        if pts is None:
            continue
        for lane_k, i in enumerate(oa):
            w = ws[i]
            ln = lanes[lane_k]
            pa_ = (ea[i][0], ea[i][1], ln[0][2])
            pb_ = (eb[i][0], eb[i][1], ln[-1][2])
            ea_ = (ea[i][0] + pa_dir[0] * ESC, ea[i][1] + pa_dir[1] * ESC, ln[0][2])
            eb_ = (eb[i][0] + pb_dir[0] * ESC, eb[i][1] + pb_dir[1] * ESC, ln[-1][2])
            w["dpts"] = [list(pa_), list(ea_)] + [list(q) for q in ln] + [list(eb_), list(pb_)]
            w["plan"] = cells_plan(w["dpts"], src["grid"], src["grid"]["layers"])
        for k in idxs:
            dp = bd[k]["dpts"]
            for u, v in zip(dp, dp[1:]):
                if u[:2] == v[:2]:
                    i_, j_ = int(round((u[0] - x0) / RES)), int(round((u[1] - y0) / RES))
                    extra[1][i_, j_] = True
                    continue
                m_ = max(int(math.dist(u[:2], v[:2]) / (RES / 2)), 1)
                for q in range(m_ + 1):
                    i_ = int(round((u[0] + (v[0] - u[0]) * q / m_ - x0) / RES))
                    j_ = int(round((u[1] + (v[1] - u[1]) * q / m_ - y0) / RES))
                    if 0 <= i_ < nx and 0 <= j_ < ny:
                        extra[0][u[2]][i_, j_] = True
        rep.update(order_ok=(oa == ob_), attempts=rep_att, perm=(oa != ob_ and oa != ob_[::-1]), vias=sum(1 for a, c in zip(pts, pts[1:]) if a[2] != c[2]), len=round(sum(math.dist(a[:2], c[:2]) for a, c in zip(pts, pts[1:])), 1),
                   spine=[[round(q[0], 2), round(q[1], 2), q[2]] for q in pts])
        report.append(rep)
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "plan.json").write_text(json.dumps(src))
    (Path(out) / "spine_report.json").write_text(json.dumps(report, indent=0))
    return report


if __name__ == "__main__":
    r = run(Path(sys.argv[1]) / "plain_input.kicad_pcb", sys.argv[2], Path(sys.argv[1]) / "plan")
    for x in r:
        print({k: v for k, v in x.items() if k != "spine"})
