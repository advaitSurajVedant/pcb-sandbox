"""E137: exact-geometry legality field for re-laying copper with each net's own width and clearance.
Run with KiCad's python (/usr/bin/python3: pcbnew + numpy + scipy).

Every pad (exact shape, HitTest), track (thick segment) and via (disc) of a window box is rasterised at RES mm into a
per-layer net-label array. For a net N the free space of a layer is: distance to any other net's copper
>= N's half width + max(N's clearance, that net's clearance, pad-local clearance). No cell inflation, no worst-case class.
Zones are ignored (they are refilled around new copper); the board edge is a wall at half width + EDGE.
"""
import heapq
import math

import numpy as np
import pcbnew
from scipy.ndimage import distance_transform_edt

MM = 1e6
EDGE = 0.3
VIA_COST = 12.0


class Field:
    def __init__(self, board, box, res=0.025):
        self.b, self.res = board, res
        ds = board.GetDesignSettings()
        self.ds = ds
        bb = board.GetBoardEdgesBoundingBox()
        ex0, ey0 = bb.GetX() / MM, bb.GetY() / MM
        ex1, ey1 = ex0 + bb.GetWidth() / MM, ey0 + bb.GetHeight() / MM
        self.edge = (ex0, ey0, ex1, ey1)
        self.x0, self.y0 = max(box[0], ex0), max(box[1], ey0)
        x1, y1 = min(box[2], ex1), min(box[3], ey1)
        self.nx, self.ny = int((x1 - self.x0) / res) + 1, int((y1 - self.y0) / res) + 1
        self.ids = {}
        self.clr = {0: 0.0}
        self.lab = np.zeros((3, self.nx, self.ny), np.int32)   # F.Cu, B.Cu, all inner layers merged (vias only)
        self.plc = np.zeros((3, self.nx, self.ny), np.float32)   # pad-local clearance (mm) of the copper in the cell
        self.minc = ds.m_MinClearance / MM
        self.xs = self.x0 + np.arange(self.nx) * res
        self.ys = self.y0 + np.arange(self.ny) * res
        for fp in board.GetFootprints():
            for pd in fp.Pads():
                self._pad(pd)
        for t in board.GetTracks():
            self.stamp(t)
        self._cache = {}

    def nid(self, name):
        if name not in self.ids:
            self.ids[name] = len(self.ids) + 1
            k = self.ds.m_NetSettings.GetEffectiveNetClass(name)
            self.clr[self.ids[name]] = max((k.GetClearance() if k else 0) or 0, self.ds.m_MinClearance) / MM
        return self.ids[name]

    def rule(self, name):
        k = self.ds.m_NetSettings.GetEffectiveNetClass(name)
        return (max((k.GetClearance() if k else 0) or 0, self.ds.m_MinClearance) / MM,
                ((k.GetTrackWidth() if k else 0) or 0) / MM, ((k.GetViaDiameter() if k else 0) or 0) / MM)

    def _sub(self, x0, y0, x1, y1):
        i0, i1 = max(0, int((x0 - self.x0) / self.res)), min(self.nx, int((x1 - self.x0) / self.res) + 2)
        j0, j1 = max(0, int((y0 - self.y0) / self.res)), min(self.ny, int((y1 - self.y0) / self.res) + 2)
        return i0, i1, j0, j1

    def _pad(self, pd):
        r = pd.GetBoundingBox()
        i0, i1, j0, j1 = self._sub(r.GetLeft() / MM, r.GetTop() / MM, r.GetRight() / MM, r.GetBottom() / MM)
        if i0 >= i1 or j0 >= j1:
            return
        name = pd.GetNetname() or "@pad%d" % id(pd)
        n = self.nid(name)
        lc = pd.GetLocalClearance()
        lc = (lc if isinstance(lc, int) else 0) / MM
        lys = [i for i, L in enumerate((pcbnew.F_Cu, pcbnew.B_Cu)) if pd.IsOnLayer(L)]
        if pd.IsOnLayer(pcbnew.In1_Cu):
            lys.append(2)
        for i in range(i0, i1):
            for j in range(j0, j1):
                if pd.HitTest(pcbnew.VECTOR2I(int(round(self.xs[i] * MM)), int(round(self.ys[j] * MM)))):
                    for ly in lys:
                        self.lab[ly, i, j] = n
                        self.plc[ly, i, j] = lc
        dr = pd.GetDrillSize()
        if dr.x > 0 and pd.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            q = pd.GetPosition()
            self._disc(q.x / MM, q.y / MM, max(dr.x, dr.y) / MM / 2, n, (0, 1, 2))

    def _disc(self, cx, cy, rad, n, lys):
        i0, i1, j0, j1 = self._sub(cx - rad, cy - rad, cx + rad, cy + rad)
        if i0 >= i1 or j0 >= j1:
            return
        d = np.hypot(self.xs[i0:i1, None] - cx, self.ys[None, j0:j1] - cy) <= rad
        for ly in lys:
            sl = self.lab[ly, i0:i1, j0:j1]
            sl[d] = n

    def _seg(self, a, e, hw, n, ly):
        i0, i1, j0, j1 = self._sub(min(a[0], e[0]) - hw, min(a[1], e[1]) - hw, max(a[0], e[0]) + hw, max(a[1], e[1]) + hw)
        if i0 >= i1 or j0 >= j1:
            return
        X = self.xs[i0:i1, None]
        Y = self.ys[None, j0:j1]
        dx, dy = e[0] - a[0], e[1] - a[1]
        L = dx * dx + dy * dy
        t = np.zeros((1, 1)) if L < 1e-12 else np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / L, 0, 1)
        d = np.hypot(X - a[0] - t * dx, Y - a[1] - t * dy) <= hw
        sl = self.lab[ly, i0:i1, j0:j1]
        sl[d] = n

    def stamp(self, t):
        """add a PCB_TRACK / PCB_VIA to the field (call again after laying copper)."""
        n = self.nid(t.GetNetname() or "@none")
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            self._disc(p.x / MM, p.y / MM, t.GetWidth(pcbnew.F_Cu) / MM / 2, n, (0, 1, 2))
        elif t.GetClass() == "PCB_TRACK":
            ly = 0 if t.GetLayer() == pcbnew.F_Cu else 1 if t.GetLayer() == pcbnew.B_Cu else 2
            if True:
                a, e = t.GetStart(), t.GetEnd()
                self._seg((a.x / MM, a.y / MM), (e.x / MM, e.y / MM), t.GetWidth() / MM / 2, n, ly)
        self._cache = {}

    def free(self, net, width=None, via=False):
        """(2, nx, ny) float: clearance slack in mm of a track centre (via centre) of `net`; >= 0 means legal."""
        key = (net, via)
        if key in self._cache:
            return self._cache[key]
        c, w, vd = self.rule(net)
        hw = (vd if via else w) / 2
        me = self.ids.get(net, -1)
        slack = np.full((3, self.nx, self.ny), 1e3, np.float32)
        vals = sorted({round(v, 5) for v in self.clr.values() if v > 0})
        for ly in (0, 1, 2):
            L = self.lab[ly]
            fore = (L > 0) & (L != me)
            for cv in vals:
                req = hw + max(c, cv)
                # which cells hold copper that demands clearance cv (>= nets with that class value)
                cl = np.zeros(len(self.clr) + 1, np.float32)
                for k, v in self.clr.items():
                    cl[k] = v
                m = fore & (np.round(cl[L], 5) == cv)
                if not m.any():
                    continue
                d = distance_transform_edt(~m) * self.res
                slack[ly] = np.minimum(slack[ly], d - req)
            pl = fore & (self.plc[ly] > c)   # pad-local clearance larger than the pair's
            if pl.any():
                d = distance_transform_edt(~pl) * self.res
                slack[ly] = np.minimum(slack[ly], d - hw - float(self.plc[ly][pl].max()))
        ex0, ey0, ex1, ey1 = self.edge
        dx = np.minimum(self.xs - ex0, ex1 - self.xs)[:, None]
        dy = np.minimum(self.ys - ey0, ey1 - self.ys)[None, :]
        e = np.minimum(dx, dy) - hw - EDGE
        slack = np.minimum(slack, e[None])
        self._cache[key] = slack
        return slack

    def ix(self, x, y):
        return int(round((x - self.x0) / self.res)), int(round((y - self.y0) / self.res))

    # --- oracle -----------------------------------------------------------------------------------------------
    def check_track(self, t, tol):
        """True if every sample along the track centreline has slack >= -tol."""
        net = t.GetNetname()
        s = self.free(net)
        ly = 0 if t.GetLayer() == pcbnew.F_Cu else 1
        a, e = t.GetStart(), t.GetEnd()
        A, E = (a.x / MM, a.y / MM), (e.x / MM, e.y / MM)
        n = max(1, int(math.dist(A, E) / self.res))
        worst = 1e9
        for k in range(n + 1):
            x, y = A[0] + (E[0] - A[0]) * k / n, A[1] + (E[1] - A[1]) * k / n
            i, j = self.ix(x, y)
            if 0 <= i < self.nx and 0 <= j < self.ny and float(s[ly, i, j]) < worst:
                worst = float(s[ly, i, j])
                self.last_xy = (round(x, 3), round(y, 3), ly, self.lab[ly, i, j], A, E)
        return worst >= -tol, worst

    def check_via(self, t, tol):
        s = self.free(t.GetNetname(), via=True)
        p = t.GetPosition()
        i, j = self.ix(p.x / MM, p.y / MM)
        if not (0 <= i < self.nx and 0 <= j < self.ny):
            return True, 1e9
        w = float(s[:, i, j].min())
        return w >= -tol, w

    # --- engine -----------------------------------------------------------------------------------------------
    def solve(self, net, pa, pb, la=None, lb=None, step=2, max_exp=400000, tol=0.0):
        """A* on a grid of step*res mm over the legal space of `net`. pa/pb (x, y); la/lb layer idx or None (both).
        Returns {"reach": "free", "path": [(x, y, layer)]} or {"reach": "walled"/"capped"}."""
        s_t = self.free(net)
        s_v = self.free(net, via=True)
        ok = (s_t >= -tol)[:, ::step, ::step]
        okv = (s_v.min(axis=0) >= -tol)[::step, ::step]
        nx, ny = ok.shape[1], ok.shape[2]
        cell = self.res * step

        def line_ok(p, q, L):
            """the straight wire pad centre -> grid cell is legal on layer L (the pad's own mouth, 0.12 mm, is exempt)."""
            n_ = max(1, int(math.dist(p, q) / self.res))
            for k in range(n_ + 1):
                x, y = p[0] + (q[0] - p[0]) * k / n_, p[1] + (q[1] - p[1]) * k / n_
                if math.dist((x, y), p) < 0.12:
                    continue
                i, j = self.ix(x, y)
                if not (0 <= i < self.nx and 0 <= j < self.ny) or s_t[L, i, j] < -tol:
                    return False
            return True

        def snap(p, L):
            """{layer: (cell x, cell y)}: nearest grid cell per layer reachable from the pad by a legal straight wire."""
            i, j = int(round((p[0] - self.x0) / cell)), int(round((p[1] - self.y0) / cell))
            out = {}
            cand = sorted(((di * di + dj * dj, di, dj) for di in range(-12, 13) for dj in range(-12, 13)))
            for _, di, dj in cand:
                x, y = i + di, j + dj
                if not (0 <= x < nx and 0 <= y < ny):
                    continue
                q = (self.x0 + x * cell, self.y0 + y * cell)
                for l in ((0, 1) if L is None else (L,)):
                    if l not in out and ok[l, x, y] and line_ok(p, q, l):
                        out[l] = (x, y)
                if len(out) == (2 if L is None else 1):
                    break
            return out
        sa, sb = snap(pa, la), snap(pb, lb)
        if not sa or not sb:
            return {"reach": "walled", "exp": 0}
        g = None
        goals = {(c[0], c[1], l) for l, c in sb.items()}
        pq, best, prev = [], {}, {}
        gc = list({(c[0], c[1]) for c in sb.values()})

        def hh(x, y):   # octile distance to the nearest goal cell (admissible)
            m = 1e18
            for gx, gy in gc:
                dx, dy = abs(x - gx), abs(y - gy)
                m = min(m, max(dx, dy) + 0.414 * min(dx, dy))
            return m
        for ly, c in sa.items():
            best[(c[0], c[1], ly)] = 0.0
            heapq.heappush(pq, (hh(c[0], c[1]), 0.0, (c[0], c[1], ly)))
        dirs = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
        n, end = 0, None
        while pq and n < max_exp:
            _, cst, s = heapq.heappop(pq)
            if cst > best.get(s, 1e18):
                continue
            n += 1
            x, y, ly = s
            if s in goals:
                end = s
                break
            for dx, dy, st in dirs:
                xx, yy = x + dx, y + dy
                if not (0 <= xx < nx and 0 <= yy < ny) or not ok[ly, xx, yy]:
                    continue
                if dx and dy and not (ok[ly, x + dx, y] and ok[ly, x, y + dy]):
                    continue
                c2 = cst + st
                t = (xx, yy, ly)
                if c2 < best.get(t, 1e18):
                    best[t] = c2
                    prev[t] = s
                    heapq.heappush(pq, (c2 + hh(xx, yy), c2, t))
            o = 1 - ly
            if ok[o, x, y] and okv[x, y]:
                t = (x, y, o)
                c2 = cst + VIA_COST
                if c2 < best.get(t, 1e18):
                    best[t] = c2
                    prev[t] = s
                    heapq.heappush(pq, (c2 + hh(x, y), c2, t))
        if end is None:
            return {"reach": "walled" if not pq else "capped", "exp": n}
        path, s = [], end
        while True:
            path.append((self.x0 + s[0] * cell, self.y0 + s[1] * cell, s[2]))
            if s not in prev:
                break
            s = prev[s]
        path.reverse()
        return {"reach": "free", "path": path, "exp": n}
