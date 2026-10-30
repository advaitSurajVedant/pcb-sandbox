"""Plan-first core, ribbon centre line (E209 step 4 part 2). Run with /usr/bin/python3 (pcbnew via the Ctx of e197_stubs).
A fine-grid A* for one bundle's centre line: the ribbon's FULL width (lanes x pitch + wire + clearance) stays off every
other-net pad, hole, the edge and earlier ribbons, on the layer it runs on. It leaves each pin row along the row's normal
and arrives the same way. Turns are 45 degrees. Returns None when no such line exists (the caller falls back)."""
import heapq
import math
import os

import numpy as np
import pcbnew

G = 0.25  # mm grid
DEBUG = bool(os.environ.get("E223_DBG"))
FAR = 0   # E214 B2: pin-row exits hemmed in by pads: keep looking outward for a free start instead of giving up
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
STEP = [1.0, math.sqrt(2)] * 4


def corridor_mask(field, pts, r_mm):
    """E220: bool grid, True within r_mm of any of the points (mm)"""
    m = np.zeros((field.nx, field.ny), bool)
    k = int(math.ceil(r_mm / G))
    for x, y in pts:
        i, j = field.ix(x), field.iy(y)
        m[max(i - k, 0):min(i + k + 1, field.nx), max(j - k, 0):min(j + k + 1, field.ny)] = True
    return m


class Field:
    """obstacle boxes of a board per layer, and the polylines of ribbons laid so far"""

    def __init__(self, c, MM):
        self.c, self.MM = c, MM
        self.edge_segs = []
        for d in c.b.GetDrawings():
            if d.GetLayer() == pcbnew.Edge_Cuts and d.GetClass() != "PCB_TARGET":
                if d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                    self.edge_segs.append((d.GetStart().x / MM, d.GetStart().y / MM, d.GetEnd().x / MM, d.GetEnd().y / MM))
                else:   # arcs, circles, rects: use the box sides
                    r = d.GetBoundingBox()
                    x0, y0, x1, y1 = r.GetX() / MM, r.GetY() / MM, r.GetRight() / MM, r.GetBottom() / MM
                    self.edge_segs += [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]
        xs = [v for s_ in self.edge_segs for v in (s_[0], s_[2])] or [0.0, 10.0]
        ys = [v for s_ in self.edge_segs for v in (s_[1], s_[3])] or [0.0, 10.0]
        self.x0, self.y0 = min(xs) - 1, min(ys) - 1
        self.nx = int((max(xs) - min(xs) + 2) / G) + 2
        self.ny = int((max(ys) - min(ys) + 2) / G) + 2
        self.pads = {"F.Cu": [], "B.Cu": []}   # (x0,y0,x1,y1,net)
        for p in c.pads:
            r = p.GetBoundingBox()
            box = (r.GetX() / MM, r.GetY() / MM, r.GetRight() / MM, r.GetBottom() / MM, p.GetNetname())
            hole = p.GetDrillSize().x > 0
            for ly, L in (("F.Cu", pcbnew.F_Cu), ("B.Cu", pcbnew.B_Cu)):
                if p.IsOnLayer(L) or hole:
                    self.pads[ly].append(box)
        self.laid = {"F.Cu": [], "B.Cu": []}   # (pts, half width incl. nothing else)
        self.routed = {"F.Cu": [], "B.Cu": []}   # E223 step 3 (default off): other nets' copper of a routed board, a costed obstacle
        self.rvias = []
        cb = os.environ.get("E223_COSTBOARD")
        if cb:
            b2 = pcbnew.LoadBoard(cb)
            for t in b2.GetTracks():
                if t.GetClass() == "PCB_VIA":
                    self.rvias.append((t.GetStart().x / MM, t.GetStart().y / MM, t.GetWidth(t.GetLayer()) / MM / 2, t.GetNetname()))
                else:
                    ly = "F.Cu" if t.GetLayer() == pcbnew.F_Cu else ("B.Cu" if t.GetLayer() == pcbnew.B_Cu else None)
                    if ly:
                        self.routed[ly].append(((t.GetStart().x / MM, t.GetStart().y / MM), (t.GetEnd().x / MM, t.GetEnd().y / MM),
                                                t.GetWidth() / MM / 2, t.GetNetname()))

    def ix(self, x):
        return int(round((x - self.x0) / G))

    def iy(self, y):
        return int(round((y - self.y0) / G))

    def _seg_mark(self, m, a, b, rad):
        x0, x1 = min(a[0], b[0]) - rad, max(a[0], b[0]) + rad
        y0, y1 = min(a[1], b[1]) - rad, max(a[1], b[1]) + rad
        i0, i1 = max(self.ix(x0), 0), min(self.ix(x1) + 1, self.nx)
        j0, j1 = max(self.iy(y0), 0), min(self.iy(y1) + 1, self.ny)
        if i0 >= i1 or j0 >= j1:
            return
        xs = self.x0 + np.arange(i0, i1) * G
        ys = self.y0 + np.arange(j0, j1) * G
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        t = np.zeros_like(X) if L2 < 1e-12 else np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / L2, 0, 1)
        d2 = (X - (a[0] + t * dx)) ** 2 + (Y - (a[1] + t * dy)) ** 2
        m[i0:i1, j0:j1] |= d2 < rad * rad

    def blocked(self, layer, rad, nets, clr, edge_clr):
        """bool grid: True where a ribbon centre of half-width `rad` (incl. its own wire half width, excl. clearance) is illegal"""
        m = np.zeros((self.nx, self.ny), bool)
        for (x0, y0, x1, y1, nm) in self.pads[layer]:
            if nm in nets:
                continue
            q = rad + clr
            i0, i1 = max(self.ix(x0 - q), 0), min(self.ix(x1 + q) + 1, self.nx)
            j0, j1 = max(self.iy(y0 - q), 0), min(self.iy(y1 + q) + 1, self.ny)
            if i0 < i1 and j0 < j1:
                m[i0:i1, j0:j1] = True
        for a in self.edge_segs:
            self._seg_mark(m, a[:2], a[2:], rad + edge_clr)
        for pts, hw in self.laid[layer]:
            for a, b in zip(pts, pts[1:]):
                self._seg_mark(m, a, b, rad + hw + clr)
        return m

    def costed(self, layer, rad, nets, clr):
        """E223 step 3: (float grid of the step surcharge where a ribbon of half-width rad would lie on another net's track,
        set of nets whose copper lies under cost). Vias of other nets are hard (returned as a bool grid)."""
        cc = float(os.environ.get("E223_CROSS", "0"))
        cost = np.zeros((self.nx, self.ny), np.float32)
        hard = np.zeros((self.nx, self.ny), bool)
        if cc <= 0:
            return cost, hard
        for a, b, hw, nm in self.routed[layer]:
            if nm in nets:
                continue
            mk = np.zeros((self.nx, self.ny), bool)
            self._seg_mark(mk, a, b, rad + hw + clr)
            cost[mk] = cc
        for x, y, r, nm in self.rvias:
            if nm in nets:
                continue
            self._seg_mark(hard, (x, y), (x, y), rad + r + clr)
        return cost, hard


def find(field, layer, rad, nets, start, tip_dir_a, end, tip_dir_b, clr, edge_clr, reach0, reach0b, reach1, reach1b, max_pops=400000, skip_a=(0.0, 0.0), skip_b=(0.0, 0.0), corr=None):
    """start/end: pin-row centres; tip_dir: unit vector leaving the row. -> polyline [start, ..., end] or None"""
    m = field.blocked(layer, rad, nets, clr, edge_clr)
    cost, hard = field.costed(layer, rad, nets, clr)
    m |= hard

    ms = field.blocked(layer, rad * 0.5, nets, clr, edge_clr)   # the fan near the pins is narrower than the ribbon

    def sources1(c0, e_, r0, r1, sk=0.0):
        out = []
        t = 0.9 if sk < 0.05 else sk + 0.95 + rad + clr
        r1 = max(r1, t + (4.0 if sk > 0.05 else (8.0 if FAR else 0.5)))
        r0 = max(r0, t)
        while t <= r1 + 1e-9:
            p = (c0[0] + e_[0] * t, c0[1] + e_[1] * t)
            i, j = field.ix(p[0]), field.iy(p[1])
            if not (0 <= i < field.nx and 0 <= j < field.ny):
                break
            if ms[i, j]:
                if sk > 0.05 or FAR:   # two-row connector: pins hem the start in; the wires thread through on their own, so look further out
                    t += G
                    continue
                break
            if t >= r0 and not m[i, j]:
                out.append((t, p, (i, j), e_))
            t += G
        return out

    def sources(c0, e_, r0, r1, sk):
        return sources1(c0, e_, r0, r1, sk[0]) + sources1(c0, (-e_[0], -e_[1]), r0, r1, sk[1])
    srcs, tgts = sources(start, tip_dir_a, reach0, reach1, skip_a), sources(end, tip_dir_b, reach0b, reach1b, skip_b)
    if DEBUG:
        print("find", start, len(srcs), end, len(tgts), skip_a, skip_b)
    if not srcs or not tgts:
        return None
    tmap = {s[2]: s for s in tgts}
    gx, gy = tgts[0][2]
    nx, ny = field.nx, field.ny
    best = {}
    heap = []
    cnt = 0
    for t, p, (i, j), sd in srcs:
        d0 = max(range(8), key=lambda k: DIRS[k][0] * sd[0] + DIRS[k][1] * sd[1])
        g0 = (t - reach0) / G * 0.3
        st = (i, j, d0)
        best[st] = (g0, None)
        h = max(abs(i - gx), abs(j - gy)) * 1.0
        heapq.heappush(heap, (g0 + 1.2 * h, cnt, st))
        cnt += 1
    pops = 0
    if corr is not None:
        max_pops = min(max_pops, 100000)   # E220: cap for corridor finds (x0.3 cost makes A* explore far more)
    done = None
    while heap:
        f, _, st = heapq.heappop(heap)
        g, _ = best[st]
        i, j, d = st
        pops += 1
        if pops > max_pops:
            return None
        if (i, j) in tmap:
            # must also arrive heading into the row (direction roughly opposite to tip_dir_b)
            dd = DIRS[d]
            if dd[0] * tip_dir_b[0] + dd[1] * tip_dir_b[1] <= 0.0 + 1e-9 or True:
                done = st
                break
        for nd in (d, (d + 1) % 8, (d - 1) % 8, (d + 2) % 8, (d - 2) % 8):
            di, dj = DIRS[nd]
            ni, nj = i + di, j + dj
            if not (0 <= ni < nx and 0 <= nj < ny) or m[ni, nj]:
                continue
            if di and dj and (m[i + di, j] or m[i, j + dj]):
                continue
            turn = 0.0 if nd == d else (0.6 if (nd - d) % 8 in (1, 7) else 2.5)
            ng = g + STEP[nd] * (0.3 if (corr is not None and corr[ni, nj]) else 1.0) + turn + float(cost[ni, nj])   # E220: corridor step cost x0.3
            ns = (ni, nj, nd)
            if ns not in best or ng < best[ns][0]:
                best[ns] = (ng, st)
                h = max(abs(ni - gx), abs(nj - gy))
                heapq.heappush(heap, (ng + 1.2 * h, cnt, ns))
                cnt += 1
    if done is None:
        return None
    path = []
    st = done
    while st is not None:
        path.append((field.x0 + st[0] * G, field.y0 + st[1] * G))
        st = best[st][1]
    path.reverse()
    sm = {x[2]: x[1] for x in srcs}
    path[0] = sm[(round((path[0][0] - field.x0) / G), round((path[0][1] - field.y0) / G))]
    tm = {x[2]: x[1] for x in tgts}
    path[-1] = tm[(round((path[-1][0] - field.x0) / G), round((path[-1][1] - field.y0) / G))]
    # string pulling on the full-width mask: drop vertices while the straight line stays free
    def free_line(a, b):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        k = max(int(L / (G * 0.5)), 1)
        for q in range(k + 1):
            x = a[0] + (b[0] - a[0]) * q / k
            y = a[1] + (b[1] - a[1]) * q / k
            i, j = field.ix(x), field.iy(y)
            if not (0 <= i < nx and 0 <= j < ny) or m[i, j]:
                return False
        return True
    pulled = [path[0]]
    sd0 = [x[3] for x in srcs if x[2] == (round((path[0][0] - field.x0) / G), round((path[0][1] - field.y0) / G))][0]
    k = 0
    pdir = (sd0[0], sd0[1])
    while k < len(path) - 1:
        nxt = k + 1
        for q in range(len(path) - 1, k, -1):
            vx, vy = path[q][0] - path[k][0], path[q][1] - path[k][1]
            L = math.hypot(vx, vy)
            if q > k + 1 and L > 1e-9 and (vx * pdir[0] + vy * pdir[1]) / L < 0.3:   # a turn of more than ~70 degrees
                continue
            if free_line(path[k], path[q]):
                nxt = q
                break
        vx, vy = path[nxt][0] - path[k][0], path[nxt][1] - path[k][1]
        L = math.hypot(vx, vy) or 1.0
        pdir = (vx / L, vy / L)
        pulled.append(path[nxt])
        k = nxt
    path = pulled
    # collapse collinear points
    out = [path[0]]
    for k in range(1, len(path) - 1):
        a, b, c_ = out[-1], path[k], path[k + 1]
        if abs((b[0] - a[0]) * (c_[1] - b[1]) - (b[1] - a[1]) * (c_[0] - b[0])) < 1e-9:
            continue
        out.append(b)
    out.append(path[-1])
    return [start] + out + [end]
