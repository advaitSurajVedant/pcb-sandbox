"""E239 (default off): spine planner. Per bus one exact centreline (fine grid A*, both layers) with room for its n lanes, a
via row where it changes layer; lanes = offsets of the spine. Output: plan.json for router/e237_trace.py (same format as
router/e237_plan.py, each wire its own one-wire bundle tagged with its bus, dpts = exact points (x, y, layer index)).
Does not read the designer's copper. usage: python3 router/core/spine.py <dir with plain_input.kicad_pcb> <bus plan.json> <out dir>"""
import heapq
import os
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
PITCH = W + CLR + (0.03 if os.environ.get("PCB_E248") == "1" else 0.003)         # lane pitch 0.4572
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
            a_, c_ = max(ix(x - r_), 0), min(max(ix(x + r_) + 1, 0), nx)
            d_, e_ = max(iy(y - r_), 0), min(max(iy(y + r_) + 1, 0), ny)
            if a_ < c_ and d_ < e_:
                gx = x0 + np.arange(a_, c_)[:, None] * RES
                gy = y0 + np.arange(d_, e_)[None, :] * RES
                Hc[a_:c_, d_:e_] |= (gx - x) ** 2 + (gy - y) ** 2 <= r_ ** 2
        if names[net] in nets_own:
            continue
        if abs(math.sin(math.radians(pa))) > 0.7:
            pw, ph = ph, pw
        if RES < 0.07:   # E241 fine grid: cells whose centre lies in the pad (the +1 cell margin would close the 0.9 mm pad-row gaps)
            a, c = max(int(math.ceil((x - pw / 2 - x0) / RES - 1e-9)), 0), min(max(int(math.floor((x + pw / 2 - x0) / RES + 1e-9)) + 1, 0), nx)
            d, e = max(int(math.ceil((y - ph / 2 - y0) / RES - 1e-9)), 0), min(max(int(math.floor((y + ph / 2 - y0) / RES + 1e-9)) + 1, 0), ny)
        else:
            a, c = max(ix(x - pw / 2), 0), min(max(ix(x + pw / 2) + 1, 0), nx)
            d, e = max(iy(y - ph / 2), 0), min(max(iy(y + ph / 2) + 1, 0), ny)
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
    if E248 and PADINFO:   # E248: drill holes at the board's/pad's own rule, as extra obstacle disks
        xs_ = x0 + np.arange(nx) * RES
        ys_ = y0 + np.arange(ny) * RES
        for (net_, box_, lm_, hole_) in PADINFO:
            if hole_ is None or net_ in own:
                continue
            hx, hy, hr, hrule = hole_
            rr = hr + max(hrule - CLR, 0.0)
            i0, i1 = max(int((hx - rr - x0) / RES) - 1, 0), min(int((hx + rr - x0) / RES) + 2, nx)
            j0, j1 = max(int((hy - rr - y0) / RES) - 1, 0), min(int((hy + rr - y0) / RES) + 2, ny)
            if i0 < i1 and j0 < j1:
                m_ = (xs_[i0:i1, None] - hx) ** 2 + (ys_[None, j0:j1] - hy) ** 2 <= rr * rr
                for li in (0, 1):
                    obs[li][i0:i1, j0:j1] |= m_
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


MODE = "S"                       # E241: "S" = old straight/taper-free ends, "E" = per-pin legs through the pad field to entry slots
SLOT_P = 0.6                     # slot pitch (legs need grid room); the stub to the lane start tapers to PITCH
LE_LIST = (2.0, 3.0, 4.0, 5.0, 6.5, 8.0)
SHIFTS = (0.0, 1.0, -1.0, 2.0, -2.0, 3.5, -3.5, 5.0, -5.0, 7.0, -7.0)   # mm from the pin-row centre to the slot line


def leg_astar(Dk, x0, y0, nx, ny, li, s, g, relax_r=0.5, relax_m=0.03):
    """one pin leg: 8-neighbour A* on layer li of the exact field Dk (window cropped), start/goal relaxed near the ends. -> [(x, y)] or None"""
    pad = 4.0
    xa, xb = min(s[0], g[0]) - pad, max(s[0], g[0]) + pad
    ya, yb = min(s[1], g[1]) - pad, max(s[1], g[1]) + pad
    i0, i1 = max(int((xa - x0) / RES), 0), min(int((xb - x0) / RES) + 1, nx)
    j0, j1 = max(int((ya - y0) / RES), 0), min(int((yb - y0) / RES) + 1, ny)
    d = Dk[li][i0:i1, j0:j1]
    thr = W / 2 + CLR + LMARG
    free = d > thr
    cs = (int(round((s[0] - x0) / RES)) - i0, int(round((s[1] - y0) / RES)) - j0)
    cg = (int(round((g[0] - x0) / RES)) - i0, int(round((g[1] - y0) / RES)) - j0)
    r = int(relax_r / RES)
    for c in (cs, cg):
        a0, a1, b0, b1 = max(c[0] - r, 0), min(c[0] + r + 1, free.shape[0]), max(c[1] - r, 0), min(c[1] + r + 1, free.shape[1])
        free[a0:a1, b0:b1] |= d[a0:a1, b0:b1] > W / 2 + CLR - relax_m
    if not (0 <= cs[0] < free.shape[0] and 0 <= cs[1] < free.shape[1] and 0 <= cg[0] < free.shape[0] and 0 <= cg[1] < free.shape[1]):
        return None
    if os.environ.get('E241_DBG2'):
        print('   astar s', cs, bool(free[cs]), round(float(d[cs]), 2), 'g', cg, bool(free[cg]), round(float(d[cg]), 2), free.shape, 'win', round(float(d.max()), 2), 'near', [round(float(v), 2) for v in d[cs[0]-3:cs[0]+4:3, cs[1]-3:cs[1]+4:3].ravel()], flush=True)
    if not free[cs] or not free[cg]:
        if os.environ.get("E250_ZDBG"):
            print("ZDBG leg_astar end blocked", bool(free[cs]), bool(free[cg]), flush=True)
        return None
    lab, _ = ndimage.label(free, structure=np.ones((3, 3)))
    if lab[cs] != lab[cg]:
        if os.environ.get("E250_ZDBG"):
            print("ZDBG leg_astar disconnected: comp sizes", int((lab == lab[cs]).sum()), int((lab == lab[cg]).sum()), free.shape, flush=True)
        return None
    pq, best, prev = [(0.0, 0.0, cs)], {cs: 0.0}, {}
    nbr = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    n = 0
    while pq:
        f, gc, u = heapq.heappop(pq)
        if gc > best.get(u, 1e18):
            continue
        if u == cg:
            break
        n += 1
        if n > 400000:
            return None
        for di, dj in nbr:
            a, c = u[0] + di, u[1] + dj
            if 0 <= a < free.shape[0] and 0 <= c < free.shape[1] and free[a, c]:
                nc = gc + RES * (1.4142 if di and dj else 1.0)
                if nc < best.get((a, c), 1e18):
                    best[(a, c)], prev[(a, c)] = nc, u
                    heapq.heappush(pq, (nc + math.hypot(a - cg[0], c - cg[1]) * RES, nc, (a, c)))
    if cg not in best:
        return None
    cells, u = [cg], cg
    while u in prev:
        u = prev[u]
        cells.append(u)
    cells.reverse()
    xy = [(x0 + (c[0] + i0) * RES, y0 + (c[1] + j0) * RES) for c in cells]

    def ok(x, y):
        i, j = int(round((x - x0) / RES)) - i0, int(round((y - y0) / RES)) - j0
        return 0 <= i < free.shape[0] and 0 <= j < free.shape[1] and bool(free[i, j])
    q = smooth(xy, ok)
    q[0], q[-1] = tuple(s), tuple(g)
    return q


def stamp_leg(Dk, x0, y0, nx, ny, li, pts):
    """other pins' legs must stay W + CLR from this one: lower Dk on layer li round the leg"""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    R = 2.0
    i0, i1 = max(int((min(xs) - R - x0) / RES), 0), min(int((max(xs) + R - x0) / RES) + 1, nx)
    j0, j1 = max(int((min(ys) - R - y0) / RES), 0), min(int((max(ys) + R - y0) / RES) + 1, ny)
    m = np.zeros((i1 - i0, j1 - j0), bool)
    for u, v in zip(pts, pts[1:]):
        k = max(int(math.dist(u, v) / (RES / 2)), 1)
        for q in range(k + 1):
            i = int(round((u[0] + (v[0] - u[0]) * q / k - x0) / RES)) - i0
            j = int(round((u[1] + (v[1] - u[1]) * q / k - y0) / RES)) - j0
            if 0 <= i < m.shape[0] and 0 <= j < m.shape[1]:
                m[i, j] = True
    dd = ndimage.distance_transform_edt(~m) * RES - W / 2 + LMARG - 0.01
    Dk[li][i0:i1, j0:j1] = np.minimum(Dk[li][i0:i1, j0:j1], dd)


FRES = 0.05      # E241: leg grid (pad-row gaps are 0.8 mm: the 0.1 mm grid with its margin closes them)
LMARG = 0.03


def end_window(es, c, out, nrm):
    """window (x0, y0, nx, ny) at FRES: a square round the pin row that holds every slot line (any side) and the room between"""
    A = np.array([np.array(e, float) for e in es] + [np.array(c, float)])
    R = max(LE_LIST) + max(SHIFTS) + 3.0
    lo, hi = A.min(0) - R, A.max(0) + R
    return float(lo[0]), float(lo[1]), int((hi[0] - lo[0]) / FRES) + 1, int((hi[1] - lo[1]) / FRES) + 1


def window_extra(extra, x0, y0, nx, ny, win):
    """earlier buses' copper (coarse global rasters) cut to the window and repeated to FRES"""
    wx0, wy0, wnx, wny = win

    def cut(a):
        i0, j0 = int(round((wx0 - x0) / RES)), int(round((wy0 - y0) / RES))
        out = np.zeros((wnx, wny), bool)
        cn, cm = wnx // 2 + 2, wny // 2 + 2
        sub = a[max(i0, 0):i0 + cn, max(j0, 0):j0 + cm]
        up = np.repeat(np.repeat(sub, 2, 0), 2, 1)
        oi, oj = max(-i0, 0) * 2, max(-j0, 0) * 2
        up = up[:wnx - oi, :wny - oj]
        out[oi:oi + up.shape[0], oj:oj + up.shape[1]] = up
        return out
    return ([cut(extra[0][0]), cut(extra[0][1])], cut(extra[1]))


def esc_legs(b, extra, es, nets, c, t, out, order, Le, li, shift, win, x0, y0, nx, ny, cache):
    """E241: legs of one bus end: pin -> slot k on the line Le beyond c (shifted sideways), on layer li, exact fine grid.
    t = travel direction of the spine, order = pins left to right. Outermost lanes first so legs never cross.
    -> (dict pin index -> [(x, y)], slots) or (None, why)"""
    global RES
    n = len(es)
    t = np.array(t, float)
    nrm = np.array([-t[1], t[0]])
    wx0, wy0, wnx, wny = win
    slots = {i: tuple(np.array(c) + np.array(out, float) * Le + nrm * (shift + (k - (n - 1) / 2) * SLOT_P)) for k, i in enumerate(order)}
    sorder = sorted(range(n), key=lambda i: abs(order.index(i) - (n - 1) / 2))   # innermost first: outer legs wrap round them
    legs = {}
    old = RES
    RES = FRES
    try:
        if "ex" not in cache.setdefault(id(win), {}):
            cache[id(win)]["ex"] = window_extra(extra, x0, y0, nx, ny, win)
        for i in sorder:
            key = (id(win), nets[i])
            if key not in cache:
                cache[key] = dist_fields(b, {nets[i]}, wx0, wy0, wnx, wny, cache[id(win)]["ex"])
            Dw = cache[key]
            if legs:
                Dw = [Dw[0].copy(), Dw[1].copy()]
                for lg in legs.values():
                    stamp_leg(Dw, wx0, wy0, wnx, wny, li, lg)
            pts = leg_astar(Dw, wx0, wy0, wnx, wny, li, es[i], slots[i])
            if pts is None:
                return None, "leg %d blocked" % i
            legs[i] = pts
    finally:
        RES = old
    return legs, slots


DE_LE = tuple(float(x) for x in os.environ.get('E241_DE_LE', '5,7,9,12').split(','))


def de_legs(ws, nm, es, c, o, order, lays, LeX):
    """E241 arm DE (control): legs = the designer's own copper from each pin up to the slot line Le beyond c, one layer, no via.
    -> (legs {i: pts}, Le, shift, layer) or None"""
    o = np.array(o, float)
    nrm = np.array([-o[1], o[0]]) if nm == 'A' else np.array([o[1], -o[0]])
    for Le in (LeX,):
        legs, cross, lay = {}, {}, set()
        for i, w in enumerate(ws):
            d = w.get("dpts")
            if not d:
                break
            pts = list(d) if nm == "A" else list(d)[::-1]
            leg = []
            for k, p in enumerate(pts):
                leg.append(p)
                if np.dot(np.array(p[:2]) - np.array(c), o) >= Le:
                    break
            else:
                break
            if len(leg) < 2 or len({int(p[2]) for p in leg}) != 1 or int(leg[0][2]) not in lays:
                break
            lay.add(int(leg[0][2]))
            q0, q1 = np.array(leg[-2][:2]), np.array(leg[-1][:2])
            t_ = (Le - np.dot(q0 - np.array(c), o)) / max(np.dot(q1 - q0, o), 1e-9)
            qx = q0 + (q1 - q0) * min(max(t_, 0.0), 1.0)
            leg[-1] = (float(qx[0]), float(qx[1]), leg[-1][2])
            legs[i] = [(float(p[0]), float(p[1])) for p in leg]
            cross[i] = float(np.dot(qx - np.array(c), nrm))
        else:
            if len(lay) == 1:
                n = len(es)
                sh = sum(cross.values()) / n
                return (legs, Le, sh, lay.pop())
    return None


def _stub(legs, c, t, order, sh, n):
    """E248: stub length from the leg ends to the lane start: tan(angle) of the sideways move <= 0.29, so neighbours stay >= W+CLR apart"""
    t = np.array(t, float)
    nrm = np.array([-t[1], t[0]])
    lat = 0.0
    for k, i in enumerate(order):
        off = float(np.dot(np.array(legs[i][-1][:2]) - np.array(c), nrm))
        lat = max(lat, abs(off - (sh + (k - (n - 1) / 2) * PITCH)))
    return min(max(1.2, 3.6 * lat + 0.3), 20.0)


E250 = os.environ.get("PCB_E250") == "1"   # E250 (default off): staggered 45-degree fan from leg end onto the lane (arm F)


def fan_f(legs, lanes, u, n, ch=0.5):
    """E250 arm F: per wire i -> (pts_xy, drop): points that replace the first `drop` points of the lane (lane listed from this end).
    Turn: the lane's first segment is not along u -> the wire goes straight on until it meets its own lane line, with a 45 degree
    chamfer (nested corners, no crossing). Else: straight on for d_i, then 45 degrees onto the lane start; d_i grows from the
    lane-side wire outward so bends never cross."""
    u = np.array(u, float)
    u = u / np.linalg.norm(u)
    nrm = np.array([-u[1], u[0]])
    info, out, fanw = {}, {}, []
    for i in range(n):
        P = np.array(legs[i][-1][:2], float)
        ln = [np.array(q[:2], float) for q in lanes[i]]
        j = next((m for m in range(1, len(ln)) if np.linalg.norm(ln[m] - ln[0]) > 1e-6), None)
        e = (ln[j] - ln[0]) / np.linalg.norm(ln[j] - ln[0]) if j else u
        sl = np.linalg.norm(ln[j] - ln[0]) if j else 0.0
        cr = u[0] * e[1] - u[1] * e[0]
        if j and abs(cr) > 0.3:
            # P + t u = ln0 + s e
            t_s = np.linalg.solve(np.array([[u[0], -e[0]], [u[1], -e[1]]]), ln[0] - P)
            t, s_ = float(t_s[0]), float(t_s[1])
            if t >= ch and s_ + ch <= sl - 0.01:
                c1 = P + u * (t - ch)
                C = P + u * t
                c2 = C + e * ch
                out[i] = ([(float(c1[0]), float(c1[1])), (float(c2[0]), float(c2[1]))], 1 if s_ + ch > 0 else 0)
                continue
        rel = ln[0] - P
        info[i] = (P, float(np.dot(P, nrm)), float(np.dot(rel, u)), float(np.dot(rel, nrm)))
    dd = {}
    for sgn in (1, -1):
        prev = None
        for i in sorted((j for j in info if info[j][3] * sgn > 0.02), key=lambda j: -sgn * info[j][1]):
            d = 0.0 if prev is None else dd[prev] + max(0.0, 1.5 * PITCH - abs(info[prev][1] - info[i][1])) + 0.15
            dd[i] = d
            prev = i
    for i, (P, l, a, dl) in info.items():
        if abs(dl) <= 0.02:
            out[i] = ([], 0)
            continue
        d = min(dd[i], max(0.0, a - abs(dl) - 0.1))
        p1 = P + u * d
        p2 = p1 + u * abs(dl) + nrm * dl
        out[i] = ([(float(p1[0]), float(p1[1])), (float(p2[0]), float(p2[1]))], 0)
    return out


E250Z = os.environ.get("PCB_E250Z") == "1"   # E250 arm Z (default off): each stub leg end -> lane end found by a small grid search


def _head(pts, L):
    """polyline cut to its first L mm"""
    out, acc = [pts[0]], 0.0
    for p in pts[1:]:
        d = math.dist(out[-1][:2], p[:2])
        if acc + d >= L:
            t = (L - acc) / max(d, 1e-9)
            out.append((out[-1][0] + (p[0] - out[-1][0]) * t, out[-1][1] + (p[1] - out[-1][1]) * t))
            break
        out.append((p[0], p[1]))
        acc += d
    return [(q[0], q[1]) for q in out]


def z_stubs(b, extra, nets, legs, lanes, side, order, li, x0, y0, nx, ny, cap=25.0):
    """E250 arm Z: for one bus end, per wire a stub from its leg end to its lane's first (side 0) / last (side 1) point, found by a
    grid search on a fine grid (outermost wire first). Obstacles: other nets' copper, pads, drill holes, earlier buses, and this
    bus's other legs, lanes and earlier stubs. -> {wire index: [(x, y), ...] points after the leg end, ending on the lane end} or None"""
    global RES
    n = len(order)
    lane = {}
    for k, i in enumerate(order):
        ln = lanes[k] if side == 0 else lanes[k][::-1]
        lane[i] = ln
    ends = {i: tuple(legs[i][-1][:2]) for i in order}
    allp = [np.array(p) for i in order for p in (ends[i], lane[i][0][:2])]
    lo, hi = np.min(allp, 0) - cap * 0 - 4.0, np.max(allp, 0) + 4.0
    win = (float(lo[0]), float(lo[1]), int((hi[0] - lo[0]) / FRES) + 1, int((hi[1] - lo[1]) / FRES) + 1)
    wx0, wy0, wnx, wny = win
    exw = window_extra(extra, x0, y0, nx, ny, win)
    sorder = sorted(order, key=lambda i: -abs(order.index(i) - (n - 1) / 2))
    placed = {}
    old = RES
    RES = FRES
    try:
        for i in sorder:
            Dw = dist_fields(b, {nets[i]}, wx0, wy0, wnx, wny, exw)
            Dw = [Dw[0].copy(), Dw[1].copy()]
            for j in order:
                if j == i:
                    continue
                stamp_leg(Dw, wx0, wy0, wnx, wny, li, legs[j])
                stamp_leg(Dw, wx0, wy0, wnx, wny, li, placed[j] if j in placed else _head([(q[0], q[1]) for q in lane[j]], 12.0))
                if j in placed:
                    stamp_leg(Dw, wx0, wy0, wnx, wny, li, _head([(q[0], q[1]) for q in lane[j]], 12.0))
            s = ends[i]
            g = tuple(lane[i][0][:2])
            if os.environ.get("E250_ZDBG"):
                sx, sy = int(round((s[0] - wx0) / FRES)), int(round((s[1] - wy0) / FRES))
                gx, gy = int(round((g[0] - wx0) / FRES)), int(round((g[1] - wy0) / FRES))
                print("ZDBG", side, order.index(i), "s d", round(float(Dw[li][sx, sy]), 2), "g d", round(float(Dw[li][gx, gy]), 2), "layer", li, flush=True)
            q = leg_astar(Dw, wx0, wy0, wnx, wny, li, s, g, relax_r=float(os.environ.get('E250_RELAX', '1.5')), relax_m=float(os.environ.get('E250_RM', '0.1')))
            if q is None or sum(math.dist(u, v) for u, v in zip(q, q[1:])) > cap:
                E250_STATS.setdefault("z_fail_at", []).append((side, order.index(i), n, [round(v, 1) for v in s + g], None if q is None else "cap"))
                return None
            placed[i] = [tuple(p) for p in q]
    finally:
        RES = old
    return {i: p[1:] for i, p in placed.items()}


def _stubF(legs, c, t, order, sh, n):
    """E250: leg end -> lane start length for arm F: last bend d_i + |move| (+margin); cap 25 mm"""
    t = np.array(t, float)
    nrm = np.array([-t[1], t[0]])
    offs = [float(np.dot(np.array(legs[i][-1][:2]) - np.array(c), nrm)) for i in order]
    tg = [sh + (k - (n - 1) / 2) * PITCH for k in range(n)]
    mv = [tg[k] - offs[k] for k in range(n)]
    L = 0.0
    for sgn in (1, -1):
        ks = sorted((k for k in range(n) if mv[k] * sgn > 0.02), key=lambda k: -sgn * offs[k])
        d = None
        for k in ks:
            d = 0.0 if d is None else d + max(0.0, 1.5 * PITCH - abs(offs[k] - offs[prevk])) + 0.15
            prevk = k
            L = max(L, d + abs(mv[k]))
    return min(max(1.2, L + 0.5), 25.0)


def _ends(pa, pb, pa_dir, pb_dir, ESC, ln, legsA, legsB, i, stA=None, stB=None):
    """full dpts of one lane: pin A, its lead (straight stub S-mode, routed leg E-mode), the lane, lead, pin B"""
    la, lb = ln[0][2], ln[-1][2]
    if legsA is None:
        return [(pa[0], pa[1], la), (pa[0] + pa_dir[0] * ESC, pa[1] + pa_dir[1] * ESC, la)] + list(ln) + \
               [(pb[0] + pb_dir[0] * ESC, pb[1] + pb_dir[1] * ESC, lb), (pb[0], pb[1], lb)]
    fa = [(x, y, la) for x, y in (stA or {}).get(i, [])]
    fb = [(x, y, lb) for x, y in (stB or {}).get(i, [])]
    return [(x, y, la) for x, y in legsA[i]] + fa + list(ln) + fb[::-1] + [(x, y, lb) for x, y in legsB[i][::-1]]


LEGAL_LOG = []
E248_STATS = {}
E250_STATS = {}
SAMETIGHT = float(os.environ.get("E248_SAME", "0.1"))   # E248: lanes of one bus closer than this (centre to centre) overlap
E248 = os.environ.get("PCB_E248") == "1"   # E248 (default off): plan check covers same-bus lanes, pads and drill holes
PADINFO = []                               # E248: (net name, bbox (x0,y0,x1,y1), layer bits, hole (x, y, r, rule)|None)


def load_padinfo(inp):
    """E248: every pad of the input via pcbnew: net, bbox, copper layers (through-hole = both), drill hole with its rule"""
    import pcbnew
    sys.path.insert(0, str(ROOT / "router/escape"))
    sys.path.insert(0, str(ROOT / "router/core"))
    import e197_stubs as S_
    import guided as G_
    c = S_.Ctx(str(inp))
    PADINFO.clear()
    for p in c.pads:
        r = p.GetBoundingBox()
        box = (r.GetX() / S_.MM, r.GetY() / S_.MM, r.GetRight() / S_.MM, r.GetBottom() / S_.MM)
        hs = p.GetDrillSize()
        hole = None
        if hs.x > 0:
            q = S_.mm(p.GetPosition())
            hole = (q[0], q[1], max(hs.x, hs.y) / S_.MM / 2, G_.hole_rule(c, p))
        th = hs.x > 0
        lm = (1 if (p.IsOnLayer(pcbnew.F_Cu) or th) else 0) | (2 if (p.IsOnLayer(pcbnew.B_Cu) or th) else 0)
        PADINFO.append((p.GetNetname(), box, lm, hole))
TIGHT = W + CLR - 0.02            # E246: two lanes of different buses closer than this (centre to centre) clash


def plan_conflicts(bd, order):
    """E246: sampled (0.05 mm) lanes of different buses on one layer closer than TIGHT.
    -> (n_by_kind {kind: segment pairs}, rows [(owner_bus_to_replan|None, kind, x, y, layer, bus_a, bus_b)])"""
    from scipy.spatial import cKDTree
    pts, meta = [[], []], [[], []]
    for k, w in enumerate(bd):
        dp = w.get("dpts")
        if not dp:
            continue
        gk = w["bundle"] if w["bundle"] is not None else ("s", k)
        a0, a1 = w.get("lane_idx") or [0, len(dp)]
        for i, (u, v) in enumerate(zip(dp, dp[1:])):
            if u[:2] == v[:2]:
                continue
            kind = "spine" if (i >= a0 and i + 1 <= a1 - 1) else "leg"
            m = max(int(math.dist(u[:2], v[:2]) / 0.05), 1)
            for q in range(m + 1):
                pts[int(u[2])].append((u[0] + (v[0] - u[0]) * q / m, u[1] + (v[1] - u[1]) * q / m))
                meta[int(u[2])].append((gk, kind, (k, i)))
    cnt, rows, seen = {}, [], set()
    for li in (0, 1):
        if len(pts[li]) < 2:
            continue
        T = cKDTree(np.array(pts[li]))
        for a, c in T.query_pairs(TIGHT):
            if E248 and meta[li][a][0] == meta[li][c][0] and math.dist(pts[li][a], pts[li][c]) >= SAMETIGHT:
                continue
            ga, ka, sa = meta[li][a]
            gb, kb, sb = meta[li][c]
            same = ga == gb
            if E248 and bd[sa[0]]["nets"][0] == bd[sb[0]]["nets"][0]:
                continue    # one net's own wires may touch
            if same and (not E248 or sa[0] == sb[0]):
                continue    # E248: lanes of one bus are checked too (different wires only)
            key = (li,) + tuple(sorted((sa, sb)))
            if key in seen:
                continue
            seen.add(key)
            kk = "-".join(sorted((ka, kb)))
            if kk == "leg-leg" and E248:
                owner = ga if same else (ga if order.index(ga) > order.index(gb) else gb)
            elif kk == "leg-leg":
                owner = None
            elif kk == "leg-spine":
                owner = ga if ka == "spine" else gb
            elif same:
                owner = ga
            else:
                owner = ga if order.index(ga) > order.index(gb) else gb
            if same:
                kk = "same:" + kk
            cnt[kk] = cnt.get(kk, 0) + 1
            rows.append((owner, kk, pts[li][a][0], pts[li][a][1], li, ga, gb))
    if E248 and PADINFO:
        for li in (0, 1):
            if not pts[li]:
                continue
            P_ = np.array(pts[li])
            own = [None] * len(P_)
            for q_, (gk_, kd_, (k_, i_)) in enumerate(meta[li]):
                own[q_] = k_
            kidx = np.array(own)
            for pi, (net_, box_, lm_, hole_) in enumerate(PADINFO):
                if not (lm_ >> li) & 1:
                    continue
                cands = []
                tc = W / 2 + CLR - 0.02
                dx = np.maximum(np.maximum(box_[0] - P_[:, 0], P_[:, 0] - box_[2]), 0)
                dy = np.maximum(np.maximum(box_[1] - P_[:, 1], P_[:, 1] - box_[3]), 0)
                hit = np.hypot(dx, dy) < tc
                if hole_ is not None:
                    hit_h = np.hypot(P_[:, 0] - hole_[0], P_[:, 1] - hole_[1]) < hole_[2] + hole_[3] + W / 2 - 0.02
                else:
                    hit_h = np.zeros(len(P_), bool)
                for kind_, hh in (("pad", hit & ~hit_h), ("hole", hit_h)):
                    seen_k = set()
                    for q_ in np.nonzero(hh)[0]:
                        k_ = int(kidx[q_])
                        if net_ in bd[k_]["nets"] or (kind_, pi, k_) in seen_k:
                            continue
                        seen_k.add((kind_, pi, k_))
                        gk_, kd_, _ = meta[li][q_]
                        owner = gk_
                        kk = kind_ + "-" + kd_
                        cnt[kk] = cnt.get(kk, 0) + 1
                        rows.append((owner, kk, P_[q_][0], P_[q_][1], li, gk_, None))
    return cnt, rows


def legal_rounds(groups, bd, plan_group, extra, stamp, x0, y0, nx, ny, report, reps):
    """E246 (PCB_E246_LEGAL=1): check every bus pair's planned lanes; re-plan the bus that owns a clashing spine with all other
    buses' copper (legs and lanes) charged and the clash spots banned; up to 5 rounds, stop when no fewer clashes over two rounds"""
    if os.environ.get("PCB_E246_LEGAL") != "1" and not E248:
        return
    order = list(groups)
    hist = []
    for rnd in range(int(os.environ.get("E248_ROUNDS", "6"))):
        cnt, rows = plan_conflicts(bd, order)
        fixable = sum(1 for r in rows if r[0] is not None) if E248 else sum(v for k_, v in cnt.items() if k_ != "leg-leg")
        LEGAL_LOG.append(dict(round=rnd, by_kind=cnt, fixable=fixable, buses_with_clash=sorted({str(r[0]) for r in rows if r[0] is not None})))
        print("legal round", rnd, cnt, "fixable", fixable, flush=True)
        hist.append(fixable)
        if fixable == 0 or rnd == int(os.environ.get("E248_ROUNDS", "6")) - 1 or (len(hist) >= 3 and hist[-1] >= hist[-3]):
            break
        todo = [g for g in order if any(r[0] == g for r in rows)]
        for gk in todo:
            idxs = groups[gk]
            old = [(bd[k].get("dpts"), bd[k].get("plan"), bd[k].get("lane_idx")) for k in idxs]
            old_rep = reps.get(gk)
            bans = [(r[2], r[3], r[4], 0.6) for r in rows if r[0] == gk]
            extra[0][0][:] = False
            extra[0][1][:] = False
            extra[1][:] = False
            stamp([k for g, ix in groups.items() if g != gk for k in ix])
            plan_group(gk, idxs, bans)
            if bd[idxs[0]].get("dpts") is None:
                for k, (d_, p_, l_) in zip(idxs, old):
                    bd[k]["dpts"], bd[k]["plan"] = d_, p_
                    if l_ is not None:
                        bd[k]["lane_idx"] = l_
                reps[gk] = old_rep
                LEGAL_LOG[-1].setdefault("no_legal_plan", []).append(str(gk))
    report[:] = [reps[g] for g in groups if g in reps]


def run(inp, planf, out):
    A = P._autopsy()
    b = A.parse_board(Path(inp))
    if E248:
        load_padinfo(inp)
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
    global MODE
    MODE = os.environ.get("E241_MODE", "S")
    only = os.environ.get("E240_ONLY")
    reps = {}

    def stamp(idxs):
        for k in idxs:
            dp = bd[k]["dpts"]
            if not dp:
                continue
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

    def plan_group(gk, idxs, bans_init=()):
        if only and str(gk) not in only.split(","):
            return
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
        if MODE in ('E', 'DE'):
            cand_a = cand_b = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        spread = max([math.dist(e, ca) for e in ea] + [math.dist(e, cb) for e in eb])
        global FUNNEL, ESC
        la = 3.0
        FUNNEL = la + 1.0
        D0, bans, rep_att = D, list(bans_init), []
        if E248 and MODE in ('E', 'DE') and n > 1 and not bans_init:
            # E248 step 2: a bus is one planar ribbon only if pins keep their order at both ends (same frame of travel).
            best_ = (-1, None)
            for pa_ in cand_a:
                for pb_ in cand_b:
                    oa0 = sorted(range(n), key=lambda i: (pa_[0] * (ea[i][1] - ca[1]) - pa_[1] * (ea[i][0] - ca[0])))
                    ob0 = sorted(range(n), key=lambda i: (-(-pb_[0]) * 0 + (-pb_[0]) * (eb[i][1] - cb[1]) - (-pb_[1]) * (eb[i][0] - cb[0])))
                    ka_ = [(pa_[0] * (ea[i][1] - ca[1]) - pa_[1] * (ea[i][0] - ca[0])) for i in range(n)]
                    kb_ = [(pb_[0] * (eb[i][1] - cb[1]) - pb_[1] * (eb[i][0] - cb[0])) for i in range(n)]
                    if max(ka_) - min(ka_) < 0.05 or max(kb_) - min(kb_) < 0.05:
                        continue   # pins in a line along the leave direction: order comes from the legs (below)
                    posb = {w_: r_ for r_, w_ in enumerate(ob0)}
                    seq = [posb[i] for i in oa0]
                    tails, idxl, prev = [], [], [-1] * n
                    import bisect
                    for q_, v_ in enumerate(seq):
                        r_ = bisect.bisect_left([seq[t_] for t_ in tails], v_)
                        if r_ == len(tails):
                            tails.append(q_)
                        else:
                            tails[r_] = q_
                        prev[q_] = tails[r_ - 1] if r_ > 0 else -1
                    keep, q_ = [], tails[-1]
                    while q_ >= 0:
                        keep.append(oa0[q_])
                        q_ = prev[q_]
                    if len(keep) > best_[0]:
                        best_ = (len(keep), sorted(keep))
            E248_STATS.setdefault("buses", 0)
            E248_STATS["buses"] += 1
            if best_[1] is not None and best_[0] < n:
                E248_STATS["split" if best_[0] >= 2 else "dropped_order"] = E248_STATS.get("split" if best_[0] >= 2 else "dropped_order", 0) + 1
                E248_STATS["wires_left_to_search"] = E248_STATS.get("wires_left_to_search", 0) + n - max(best_[0], 0)
                sub = [idxs[i] for i in best_[1]] if best_[0] >= 2 else []
                for k in idxs:
                    if k not in sub:
                        bd[k]["dpts"], bd[k]["plan"] = None, None
                if sub:
                    plan_group(gk, sub, [(0, 0, 0, 0)][:0] or ())
                else:
                    report.append(dict(bus=str(gk), n=n, nets=[w["nets"][0] for w in ws], why="pin order differs at the two ends"))
                return
        legcache = {}
        legres = {}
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
            LES_ = DE_LE if MODE == 'DE' else (None,)
            for pa_dir, LeA_ in [(d_, L_) for d_ in cand_a for L_ in LES_]:
                for pb_dir, LeB_ in [(d_, L_) for d_ in cand_b for L_ in LES_]:
                    if MODE == 'DE' and pts is not None:
                        continue
                    oa_ = sorted(range(n), key=lambda i: cr_(np.array(pa_dir), ea[i], ca))
                    ob2_ = sorted(range(n), key=lambda i: cr_(-np.array(pb_dir), eb[i], cb))
                    legsA = legsB = None
                    if MODE in ("E", "DE"):
                        nets_ = [w["nets"][0] for w in ws]
                        tA, tB = np.array(pa_dir, float), -np.array(pb_dir, float)
                        res_ = {}
                        wins = {'A': end_window(ea, ca, pa_dir, np.array([-pa_dir[1], pa_dir[0]])), 'B': end_window(eb, cb, pb_dir, np.array([pb_dir[1], -pb_dir[0]]))}
                        for nm_, es_, c_, t_, o_, ord_, lays_ in (("A", ea, ca, tA, pa_dir, oa_, sl), ("B", eb, cb, tB, pb_dir, ob2_, gl)):
                            got = None
                            ck_ = (nm_, tuple(o_), tuple(ord_), LeA_ if nm_ == 'A' else LeB_)
                            if ck_ in legres:
                                res_[nm_] = legres[ck_]
                                continue
                            if MODE == "DE":
                                got = de_legs(ws, nm_, es_, c_, o_, ord_, lays_, ck_[3])
                                res_[nm_] = legres[ck_] = got
                                continue
                            for Le in LE_LIST:
                                for sh in SHIFTS:
                                    for li_ in lays_:
                                        lg_, sl_ = esc_legs(b, extra, es_, nets_, c_, t_, o_, ord_, Le, li_, sh, wins[nm_], x0, y0, nx, ny, legcache)
                                        if os.environ.get('E241_DBG') and lg_ is None:
                                            print('  try', nm_, Le, sh, li_, sl_, flush=True)
                                        if lg_ is not None:
                                            got = (lg_, Le, sh, li_)
                                            break
                                    if got:
                                        break
                                if got:
                                    break
                            res_[nm_] = legres[ck_] = got
                        if res_["A"] is None or res_["B"] is None:
                            why = "legs blocked (%s)" % ",".join(k for k, v in res_.items() if v is None)
                            continue
                        legsA, legsB = res_["A"][0], res_["B"][0]
                        if E248:   # lane order = the order in which the legs end across the lane (not the pins' sort, which ties on a column)
                            nA_ = np.array([-pa_dir[1], pa_dir[0]], float)
                            nB_ = np.array([pb_dir[1], -pb_dir[0]], float)
                            oa_ = sorted(range(n), key=lambda i: float(np.dot(np.array(legsA[i][-1][:2]) - np.array(ca), nA_)))
                            ob2_ = sorted(range(n), key=lambda i: float(np.dot(np.array(legsB[i][-1][:2]) - np.array(cb), nB_)))
                            if oa_ != ob2_:
                                why = "leg ends cross between the two ends"
                                continue
                        stA = stB = 1.2
                        if E250:   # E250 arm F: stub long enough for the staggered 45-degree fan
                            stA = _stubF(legsA, ca, pa_dir, oa_, res_["A"][2], n)
                            stB = _stubF(legsB, cb, -np.array(pb_dir), ob2_, res_["B"][2], n)
                        elif E248:   # E248: the stub from the leg end to the lane start is long enough that neighbouring diagonals keep >= W+CLR apart
                            stA = _stub(legsA, ca, pa_dir, oa_, res_["A"][2], n)
                            stB = _stub(legsB, cb, -np.array(pb_dir), ob2_, res_["B"][2], n)
                        ta = (res_["A"][1] + stA, [res_["A"][3]], res_["A"][2])
                        tb = (res_["B"][1] + stB, [res_["B"][3]], res_["B"][2])
                        esc_used = 0.0
                        nA, nB = np.array([-pa_dir[1], pa_dir[0]]), np.array([pb_dir[1], -pb_dir[0]])
                        sa = (ca[0] + pa_dir[0] * ta[0] + nA[0] * ta[2], ca[1] + pa_dir[1] * ta[0] + nA[1] * ta[2])
                        sb = (cb[0] + pb_dir[0] * tb[0] + nB[0] * tb[2], cb[1] + pb_dir[1] * tb[0] + nB[1] * tb[2])
                    else:
                        ESC = 1.6
                        La = ESC + max(spread - hw + W / 2, 0.0) + 0.3
                        ta, tb, esc_used = (La, sl), (La, gl), ESC
                        sa = (ca[0] + pa_dir[0] * ta[0], ca[1] + pa_dir[1] * ta[0])
                        sb = (cb[0] + pb_dir[0] * tb[0], cb[1] + pb_dir[1] * tb[0])
                    if not all(0 <= (u_[0] - x0) / RES < nx - 1 and 0 <= (u_[1] - y0) / RES < ny - 1 for u_ in (sa, sb)):
                        q, w_ = None, "spine start outside window"
                    else:
                        q, w_ = spine_search(D, x0, y0, nx, ny, hw, rowhw, sa, sb, ta[1], tb[1], [], [(sa, pa_dir), (sb, pb_dir)])
                    if os.environ.get('E241_DBG'):
                        print('  spine', gk, pa_dir, pb_dir, 'ok' if q is not None else w_, [round(x, 1) for x in sa + sb], flush=True)
                    if q is not None:
                        L_ = (0 if oa_ == ob2_ else 1000.0) + sum(math.dist(u[:2], v[:2]) for u, v in zip(q, q[1:])) + VIA_COST * sum(u[2] != v[2] for u, v in zip(q, q[1:]))
                        if L_ < bestlen:
                            ord_best = (oa_, ob2_)
                            bestlen, pts, why, bd_ = L_, q, w_, (pa_dir, pb_dir, ta[0], tb[0], esc_used, legsA, legsB)
                    elif pts is None:
                        why = w_
            if pts is not None:
                pa_dir, pb_dir, La_, Lb_, ESC, legsA, legsB = bd_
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
            if E248:
                oa, ob_ = ord_best
            tpts = pts
            lanes = offset_lanes(tpts, n, ea, eb, oa)
            if pts is None:
                break
            dl = []
            fA = fB = None
            if E250 and legsA:
                gA = fan_f(legsA, {i: lanes[k] for k, i in enumerate(oa)}, pa_dir, n)
                gB = fan_f(legsB, {i: lanes[k][::-1] for k, i in enumerate(oa)}, pb_dir, n)
                nl_ = []
                for k, i in enumerate(oa):
                    ln_ = lanes[k]
                    pa_, da_ = gA[i]
                    pb_, db_ = gB[i]
                    nl_.append([(x, y, ln_[0][2]) for x, y in pa_] + ln_[da_:len(ln_) - db_] + [(x, y, ln_[-1][2]) for x, y in pb_[::-1]])
                lanes = nl_
            if E250Z and legsA:   # arm Z: stubs by grid search, from the raw lanes (not the fan)
                lz = offset_lanes(tpts, n, ea, eb, oa)
                nets_z = [w["nets"][0] for w in ws]
                zA = z_stubs(b, extra, nets_z, legsA, lz, 0, oa, int(lz[0][0][2]), x0, y0, nx, ny)
                zB = z_stubs(b, extra, nets_z, legsB, lz, 1, oa, int(lz[0][-1][2]), x0, y0, nx, ny)
                E250_STATS["z_try"] = E250_STATS.get("z_try", 0) + 1
                if zA is not None and zB is not None:
                    E250_STATS["z_ok"] = E250_STATS.get("z_ok", 0) + 1
                    lanesZ = [[(x, y, lz[k][0][2]) for x, y in zA[i][:-1]] + list(lz[k]) + [(x, y, lz[k][-1][2]) for x, y in zB[i][:-1][::-1]]
                              for k, i in enumerate(oa)]
                    bF = check_lanes(D0, [_ends(ea[i], eb[i], pa_dir, pb_dir, ESC, lanes[k], legsA, legsB, i, None, None) for k, i in enumerate(oa)], x0, y0, nx, ny)
                    bZ = check_lanes(D0, [_ends(ea[i], eb[i], pa_dir, pb_dir, ESC, lanesZ[k], legsA, legsB, i, None, None) for k, i in enumerate(oa)], x0, y0, nx, ny)
                    E250_STATS["z_bad_F_Z"] = E250_STATS.get("z_bad_F_Z", []) + [(str(gk), n, len(bF), len(bZ))]
                    if len(bZ) <= len(bF):
                        lanes = lanesZ
                        E250_STATS["z_used"] = E250_STATS.get("z_used", 0) + 1
                else:
                    E250_STATS["z_fail"] = E250_STATS.get("z_fail", 0) + 1
            for lane_k, i in enumerate(oa):
                ln = lanes[lane_k]
                dl.append(_ends(ea[i], eb[i], pa_dir, pb_dir, ESC, ln, legsA, legsB, i, fA, fB))
            bad = check_lanes(D0, dl, x0, y0, nx, ny) if CHECK else []
            if E250 and legsA and bad and os.environ.get("E250_LEGFILTER") == "1":
                segs_ = [(np.array(l_[m][:2]), np.array(l_[m + 1][:2])) for L_ in (legsA, legsB) for l_ in L_.values() for m in range(len(l_) - 1)]
                def _nearleg(x_, y_):
                    p_ = np.array([x_, y_])
                    for a_, b_ in segs_:
                        ab_ = b_ - a_
                        t_ = min(max(float(np.dot(p_ - a_, ab_)) / (float(np.dot(ab_, ab_)) + 1e-12), 0.0), 1.0)
                        if np.linalg.norm(p_ - (a_ + ab_ * t_)) < 0.2:
                            return True
                    return False
                nb_ = len(bad)
                bad = [k_ for k_ in bad if k_[3] == "self" or not _nearleg(k_[0], k_[1])]
                E250_STATS["legfilter_removed"] = E250_STATS.get("legfilter_removed", 0) + nb_ - len(bad)
            rep_att.append(len(bad))
            if os.environ.get("E248_DBG") and bad:
                sf = [k_ for k_ in bad if k_[3] == 'self'][:1]
                for (bx_, by_, bl_, _k) in sf:
                    print("DBG self at", round(bx_, 2), round(by_, 2), bl_, flush=True)
                    for kk_, d_ in enumerate(dl):
                        print("DBGN", kk_, [(round(q[0], 2), round(q[1], 2)) for q in d_], flush=True)
                    print("DBGL", [[(round(q[0], 2), round(q[1], 2)) for q in l_] for l_ in lanes[:2]], "fA", (fA or {}).get(oa[1]), "pa_dir", pa_dir, "legs", legsA[oa[1]][-2:], flush=True)
                    for kk_, d_ in enumerate(dl):
                        print("DBG lane", kk_, [(round(q[0], 2), round(q[1], 2), q[2]) for q in d_ ][-9:], flush=True)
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
            return
        if E248 and any(k_[3] in ('self', 'wire') for k_ in bad):
            E248_STATS["dropped_check"] = E248_STATS.get("dropped_check", 0) + 1
            for k in idxs:
                bd[k]["dpts"], bd[k]["plan"] = None, None
            rep["why"] = "plan check not clean: " + str(sorted({k_[3] for k_ in bad}))
            report.append(rep)
            return
        for lane_k, i in enumerate(oa):
            w = ws[i]
            ln = lanes[lane_k]
            w["dpts"] = [list(q) for q in _ends(ea[i], eb[i], pa_dir, pb_dir, ESC, ln, legsA, legsB, i, fA, fB)]
            w["plan"] = cells_plan(w["dpts"], src["grid"], src["grid"]["layers"])
            w["lane_idx"] = [len(legsA[i]) + len((fA or {}).get(i, [])) if legsA else 2, len(w["dpts"]) - (len(legsB[i]) + len((fB or {}).get(i, [])) if legsB else 2)]
        stamp(idxs)
        rep.update(order_ok=(oa == ob_), attempts=rep_att, perm=(oa != ob_ and oa != ob_[::-1]), vias=sum(1 for a, c in zip(pts, pts[1:]) if a[2] != c[2]), len=round(sum(math.dist(a[:2], c[:2]) for a, c in zip(pts, pts[1:])), 1),
                   spine=[[round(q[0], 2), round(q[1], 2), q[2]] for q in pts])
        report.append(rep)
        reps[gk] = rep

    for gk, idxs in groups.items():
        plan_group(gk, idxs)
    legal_rounds(groups, bd, plan_group, extra, stamp, x0, y0, nx, ny, report, reps)
    Path(out).mkdir(parents=True, exist_ok=True)
    print("E248_STATS", E248_STATS, E250_STATS, flush=True)
    (Path(out) / "plan.json").write_text(json.dumps(src))
    (Path(out) / "legal_log.json").write_text(json.dumps(LEGAL_LOG, indent=0, default=str))
    (Path(out) / "spine_report.json").write_text(json.dumps(report, indent=0))
    return report


if __name__ == "__main__":
    r = run(Path(sys.argv[1]) / "plain_input.kicad_pcb", sys.argv[2], Path(sys.argv[1]) / "plan")
    for x in r:
        print({k: v for k, v in x.items() if k != "spine"})
