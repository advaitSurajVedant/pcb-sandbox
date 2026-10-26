"""E066: what blocks an open connection on a routed board. Run with KiCad's python (/usr/bin/python3: pcbnew + numpy).

Grid (cell ~ half a pitch) on F.Cu/B.Cu. Other nets' pads, the board edge are hard walls; other nets' tracks and vias
are soft (a path may cross them at a cost). The cheapest path from one open end to the other crosses some wires; wires
are grouped into bundles (same layer, near parallel, within 2 pitches, different nets). Reports per open:
  reach  'free'   a legal path exists with no copper crossed (the grid A* would have found it)
         'bundle' crossing only soft copper: n_wires, n_bundles, n_single (bundles of 1 wire)
         'walled' no path even through all tracks (pads/edge wall it in)
"""
import heapq
import math
import os
import sys
import time

import numpy as np
import pcbnew

MM = 1e6
SOFT = 30.0     # extra cost (cells) for one soft cell
VIA = 12.0
VIAS = bool(os.environ.get("BUNDLE_VIAS"))   # E107: other nets' vias are hard walls (pad radius + clearance)
NOCUT = bool(os.environ.get("BUNDLE_NOCUT"))   # E101: no corner-cutting diagonals (default off)


def _pitch(b):
    ds = b.GetDesignSettings()
    nc = ds.m_NetSettings.GetDefaultNetclass()
    w = max(nc.GetTrackWidth() or 0, ds.m_TrackMinWidth)
    c = max(nc.GetClearance() or 0, ds.m_MinClearance)
    try:   # worst case over every net class (what fr_keepout's Checker does)
        for _, k in ds.m_NetSettings.GetNetclasses().items():
            w = max(w, k.GetTrackWidth() or 0)
            c = max(c, k.GetClearance() or 0)
    except Exception:  # noqa: BLE001
        pass
    return w / MM, c / MM


class Model:
    def __init__(self, path, cell_scale=1.0, cell_min=0.12, window=None):
        self.b = b = pcbnew.LoadBoard(str(path))
        self.w, self.c = _pitch(b)
        bb = b.GetBoardEdgesBoundingBox()
        self.x0, self.y0 = bb.GetX() / MM, bb.GetY() / MM
        self.x1, self.y1 = self.x0 + bb.GetWidth() / MM, self.y0 + bb.GetHeight() / MM
        if window:   # E069: grid only over this box (clamped to the board); outside it is a wall
            self.x0, self.y0, self.x1, self.y1 = (max(self.x0, window[0]), max(self.y0, window[1]),
                                                  min(self.x1, window[2]), min(self.y1, window[3]))
        self.mouth = 0.35
        self.via = 0.8
        self.cell = max(cell_min, (self.w + self.c) / 2 * cell_scale)
        self.nx = int((self.x1 - self.x0) / self.cell) + 3
        self.ny = int((self.y1 - self.y0) / self.cell) + 3
        self.uuid = {}
        self.items = []   # (kind, layer_idx_list, geom, net, width/radius)
        for fp in b.GetFootprints():
            for pd in fp.Pads():
                r = pd.GetBoundingBox()
                ly = [i for i, L in enumerate((pcbnew.F_Cu, pcbnew.B_Cu)) if pd.IsOnLayer(L)]
                self.items.append(("pad", ly, (r.GetLeft() / MM, r.GetTop() / MM, r.GetRight() / MM, r.GetBottom() / MM),
                                   pd.GetNetname(), 0))
        for t in b.GetTracks():
            if t.GetClass() == "PCB_VIA":
                p = t.GetPosition()
                self.items.append(("via", [0, 1], (p.x / MM, p.y / MM), t.GetNetname(), t.GetWidth(pcbnew.F_Cu) / MM / 2))
            elif t.GetClass() == "PCB_TRACK":
                a, e = t.GetStart(), t.GetEnd()
                ly = 0 if t.GetLayer() == pcbnew.F_Cu else 1 if t.GetLayer() == pcbnew.B_Cu else None
                if ly is not None:
                    self.uuid[len(self.items)] = t.m_Uuid.AsString()
                    self.items.append(("trk", [ly], ((a.x / MM, a.y / MM), (e.x / MM, e.y / MM)), t.GetNetname(),
                                       t.GetWidth() / MM / 2))
        self.holes = []   # E101: (x, y, drill radius, is NPTH) of every pad with a hole
        if os.environ.get("BUNDLE_HOLES"):
            ds = b.GetDesignSettings()
            self.hc = max(getattr(ds, "m_HoleClearance", 0) or 0, getattr(ds, "m_HoleToHoleMin", 0) or 0, int(0.25 * MM)) / MM
            for fp in b.GetFootprints():
                for pd in fp.Pads():
                    dr = pd.GetDrillSize()
                    if dr.x > 0:
                        q = pd.GetPosition()
                        lc = pd.GetLocalClearance()
                        lc = (lc if isinstance(lc, int) else 0) / MM   # a pad's own clearance (4.3 mm on P8000 mounting holes)
                        self.holes.append((q.x / MM, q.y / MM, max(dr.x, dr.y) / MM / 2,
                                           pd.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH, max(self.hc, lc)))
        self._bundles()
        self.hard = np.zeros((2, self.nx, self.ny), np.int16)
        self.soft = np.zeros((2, self.nx, self.ny), np.int16)
        self.lab = np.zeros((2, self.nx, self.ny), np.int32)
        self.stamps = {}
        for i, it in enumerate(self.items):
            if window and not self._inside(it):
                continue
            self._stamp(i, +1)

    def _inside(self, it):
        g, m = it[2], self.w / 2 + self.c + it[4] + 0.2
        if it[0] == "pad":
            bx = (g[0], g[1], g[2], g[3])
        elif it[0] == "via":
            bx = (g[0], g[1], g[0], g[1])
        else:
            bx = (min(g[0][0], g[1][0]), min(g[0][1], g[1][1]), max(g[0][0], g[1][0]), max(g[0][1], g[1][1]))
        return not (bx[2] + m < self.x0 or bx[0] - m > self.x1 or bx[3] + m < self.y0 or bx[1] - m > self.y1)

    # --- bundles: union-find over near-parallel tracks of different nets on one layer
    def _bundles(self):
        trk = [i for i, it in enumerate(self.items) if it[0] == "trk"]
        par = {i: i for i in trk}

        def f(i):
            while par[i] != i:
                par[i] = par[par[i]]
                i = par[i]
            return i
        grid = {}
        for i in trk:
            (a, e), ly = self.items[i][2], self.items[i][1][0]
            for cx in range(int(min(a[0], e[0]) // 2) - 1, int(max(a[0], e[0]) // 2) + 2):
                for cy in range(int(min(a[1], e[1]) // 2) - 1, int(max(a[1], e[1]) // 2) + 2):
                    grid.setdefault((ly, cx, cy), []).append(i)
        reach = 2 * (self.w + self.c)
        for ids in grid.values():
            for ii in range(len(ids)):
                for jj in range(ii + 1, len(ids)):
                    i, j = ids[ii], ids[jj]
                    if f(i) == f(j) or self.items[i][3] == self.items[j][3]:
                        continue
                    if _parallel_near(self.items[i][2], self.items[j][2], reach):
                        par[f(i)] = f(j)
        self.bundle = {i: f(i) for i in trk}
        size = {}
        for i in trk:
            size.setdefault(self.bundle[i], set()).add(i)
        self.bsize = {k: len(v) for k, v in size.items()}

    def _cells(self, it, grow):
        kind, ly, g, net, r = it
        cell = self.cell
        if kind == "pad":
            x0, y0, x1, y1 = g[0] - grow, g[1] - grow, g[2] + grow, g[3] + grow
            xs = range(int((x0 - self.x0) / cell), int((x1 - self.x0) / cell) + 1)
            ys = range(int((y0 - self.y0) / cell), int((y1 - self.y0) / cell) + 1)
            return [(x, y) for x in xs for y in ys]
        if kind == "via":
            R = r + grow
            cx, cy = (g[0] - self.x0) / cell, (g[1] - self.y0) / cell
            n = int(R / cell) + 1
            return [(x, y) for x in range(int(cx) - n, int(cx) + n + 1) for y in range(int(cy) - n, int(cy) + n + 1)
                    if math.hypot((x + .5) * cell - (g[0] - self.x0), (y + .5) * cell - (g[1] - self.y0)) <= R]
        (a, e) = g
        R = r + grow
        out = set()
        L = math.dist(a, e)
        n = max(1, int(L / (cell * 0.7)))
        m = int(R / cell) + 1
        for k in range(n + 1):
            px, py = a[0] + (e[0] - a[0]) * k / n, a[1] + (e[1] - a[1]) * k / n
            cx, cy = int((px - self.x0) / cell), int((py - self.y0) / cell)
            for x in range(cx - m, cx + m + 1):
                for y in range(cy - m, cy + m + 1):
                    if math.hypot((x + .5) * cell - (px - self.x0), (y + .5) * cell - (py - self.y0)) <= R:
                        out.add((x, y))
        return list(out)

    def _stamp(self, i, sign, arrs=None):
        it = self.items[i]
        hard, soft, lab = arrs or (self.hard, self.soft, self.lab)
        grow = self.w / 2 + self.c
        cells = self.stamps.get(i)
        if cells is None:
            cells = self.stamps[i] = [(x, y) for x, y in self._cells(it, grow) if 0 <= x < self.nx and 0 <= y < self.ny]
        if not cells:
            return
        xs = np.fromiter((c[0] for c in cells), np.int32)
        ys = np.fromiter((c[1] for c in cells), np.int32)
        tgt = hard if (it[0] == "pad" or (VIAS and it[0] == "via")) else soft
        for ly in it[1]:
            np.add.at(tgt[ly], (xs, ys), sign)
            if sign > 0 and tgt is soft:
                lab[ly][xs, ys] = self.bundle.get(i, -1 - i)

    def solve(self, net, pa, pb, max_exp=600000, la=None, lb=None, strict=False, extra_hard=None, costmap=None, viacost=None):
        """Cheapest path pa -> pb for `net`; own-net copper is free. Returns dict.
        E115 (all default off): strict = other nets' tracks are walls too (a legal route, no crossing); extra_hard =
        (2,nx,ny) bool cells that are walls; costmap = (2,nx,ny) float step-cost multiplier; viacost = (nx,ny) added to a via."""
        hard, soft, lab = self.hard.copy(), self.soft.copy(), self.lab
        for i, it in enumerate(self.items):
            if it[3] == net:
                self._stamp(i, -1, (hard, soft, lab))
        if strict:
            hard += (soft > 0).astype(hard.dtype)
            soft[:] = 0
        if extra_hard is not None:
            hard += extra_hard.astype(hard.dtype)
        # board edge: outside the bbox margin is a wall
        cell = self.cell
        m = int((self.w / 2 + 0.3) / cell)
        hard[:, :m, :] += 1
        hard[:, -m:, :] += 1
        hard[:, :, :m] += 1
        hard[:, :, -m:] += 1
        # a via is fatter than a track: forbid it where copper of other nets is within (via - track)/2 + a hole margin
        from scipy.ndimage import binary_dilation
        k = int(math.ceil(((self.via - self.w) / 2 + 0.1) / cell))
        st = np.ones((2 * k + 1, 2 * k + 1), bool)
        nov = [binary_dilation((hard[L] > 0) | (soft[L] > 0), st) for L in (0, 1)]
        hm = np.zeros((self.nx, self.ny), bool)
        for hx, hy, hr, npth, hc in self.holes:   # E101: holes keep vias (and, NPTH, tracks) away
            for R, tgt in ((hr + self.via / 2 + hc + 0.5 * cell, nov), (hr + self.w / 2 + hc + 0.7 * cell, hm if npth else None)):
                if tgt is None:
                    continue
                cx, cy = (hx - self.x0) / cell, (hy - self.y0) / cell
                n = int(R / cell) + 1
                for x in range(max(0, int(cx) - n), min(self.nx, int(cx) + n + 1)):
                    for y in range(max(0, int(cy) - n), min(self.ny, int(cy) + n + 1)):
                        if math.hypot((x + .5) * cell - (hx - self.x0), (y + .5) * cell - (hy - self.y0)) <= R:
                            if tgt is nov:
                                nov[0][x, y] = nov[1][x, y] = True
                            else:
                                hm[x, y] = True
        ix = lambda p: (int((p[0] - self.x0) / cell), int((p[1] - self.y0) / cell))
        a, g = ix(pa), ix(pb)
        if la is not None or lb is not None:   # open the pad's own mouth: neighbours' clearance must not wall the ends in
            r = max(1, int(self.mouth / cell))
            for (cx, cy), L in ((a, la), (g, lb)):
                for LL in ((0, 1) if L is None else (L,)):   # E115: a via end opens both layers
                    hard[LL, max(0, cx - r):cx + r + 1, max(0, cy - r):cy + r + 1] = 0
        hard[:, hm] += 1   # NPTH keep-out stays closed even at a pad's mouth
        starts = [(a[0], a[1], ly) for ly in ((0, 1) if la is None else (la,))]
        pq, best, prev = [], {}, {}
        for s in starts:
            best[s] = 0.0
            heapq.heappush(pq, (0.0, s))
        dirs = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414),
                (-1, -1, 1.414)]
        n = 0
        end = None
        t0 = time.monotonic()
        near = lambda x, y, ly=None: x == g[0] and y == g[1] and (lb is None or ly == lb)
        while pq and n < max_exp:
            cst, s = heapq.heappop(pq)
            if cst > best.get(s, 1e18):
                continue
            n += 1
            x, y, ly = s
            if near(x, y, ly):
                end = s
                break
            for dx, dy, st in dirs:
                nx_, ny_ = x + dx, y + dy
                if not (0 <= nx_ < self.nx and 0 <= ny_ < self.ny) or hard[ly, nx_, ny_] > 0:
                    continue
                if NOCUT and dx and dy and (hard[ly, x + dx, y] > 0 or hard[ly, x, y + dy] > 0):
                    continue   # E101: a diagonal step may not cut the corner of a blocked cell
                c2 = cst + (st if costmap is None else st * float(costmap[ly, nx_, ny_])) + (SOFT if soft[ly, nx_, ny_] > 0 else 0.0)
                t = (nx_, ny_, ly)
                if c2 < best.get(t, 1e18):
                    best[t] = c2
                    prev[t] = s
                    heapq.heappush(pq, (c2 + 0.0, t))
            o = 1 - ly
            if hard[o, x, y] == 0 and hard[ly, x, y] == 0 and not nov[o][x, y] and not nov[ly][x, y]:
                c2 = cst + VIA + (0.0 if viacost is None else float(viacost[x, y])) + (SOFT if soft[o, x, y] > 0 else 0.0)
                t = (x, y, o)
                if c2 < best.get(t, 1e18):
                    best[t] = c2
                    prev[t] = s
                    heapq.heappush(pq, (c2, t))
        if end is None:
            return {"reach": "walled" if not pq else "capped", "exp": n, "s": round(time.monotonic() - t0, 1)}
        wires, bundles, s = set(), set(), end
        path = []
        while True:
            x, y, ly = s
            path.append((self.x0 + (x + .5) * cell, self.y0 + (y + .5) * cell, ly))
            if soft[ly, x, y] > 0:
                bundles.add(int(lab[ly, x, y]))
            if s not in prev:
                break
            s = prev[s]
        singles = sum(1 for k in bundles if self.bsize.get(k, 1) <= 1)
        path.reverse()
        members = sorted(self.uuid[i] for i, k in self.bundle.items() if k in bundles and i in self.uuid)
        return {"path": path, "members": members, "bundle_ids": sorted(bundles), "reach": "free" if not bundles else "bundle", "n_bundles": len(bundles), "n_single": singles,
                "n_in_bundle": sum(self.bsize.get(k, 1) for k in bundles), "exp": n, "s": round(time.monotonic() - t0, 1)}


def _parallel_near(s1, s2, reach):
    (a, b), (c, d) = s1, s2
    v1, v2 = (b[0] - a[0], b[1] - a[1]), (d[0] - c[0], d[1] - c[1])
    l1, l2 = math.hypot(*v1), math.hypot(*v2)
    if l1 < 0.5 or l2 < 0.5:
        return False
    if abs(v1[0] * v2[1] - v1[1] * v2[0]) / (l1 * l2) > 0.17:
        return False
    # perpendicular distance of c from line a-b and overlap along a-b
    def perp(p):
        return abs((p[0] - a[0]) * v1[1] - (p[1] - a[1]) * v1[0]) / l1
    if min(perp(c), perp(d)) > reach:
        return False
    t = lambda p: ((p[0] - a[0]) * v1[0] + (p[1] - a[1]) * v1[1]) / l1
    lo, hi = max(0.0, min(t(c), t(d))), min(l1, max(t(c), t(d)))
    return hi - lo >= 1.0
