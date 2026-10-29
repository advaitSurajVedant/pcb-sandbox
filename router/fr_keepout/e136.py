"""E136 plan stage (switch PCB_E136): lay copper before Freerouting. Run with KiCad's python (pcbnew + numpy).

Pass 1: every required connection, shortest first, with our own grid A* on ONE signal layer (F.Cu or B.Cu), no via, the
board's own net-class width and clearance, detours allowed; laid copper is kept (an obstacle for later connections).
Pass 2: each connection pass 1 left is searched on both layers with a via move (high cost, so only the crossing stretch
changes layer); vias may only sit on a lattice of spacing via diameter + clearance, so vias of connections that cross the
same bundle line up in one row, side by side. A connection that fails with the lattice is retried with vias anywhere
('alone'). Obstacles: other nets' pads (bbox, circle for round), laid copper, board edge, no-track rule areas, NPTH holes.
Exact point-to-shape distances on a cell grid (pitch PITCH mm), so a cell centre is legal when its true distance clears.
"""
import heapq
import json
import math
import os
import time
from collections import defaultdict

import numpy as np
import pcbnew

from . import plan_input

MM = 1e6
PITCH = float(os.environ.get("E136_PITCH", "0.1"))
VIA_COST = float(os.environ.get("E136_VIACOST", "40"))
LAYERS = (pcbnew.F_Cu, pcbnew.B_Cu)
DIRS = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]


def _d_rect(X, Y, r):
    dx = np.maximum(np.maximum(r[0] - X, X - r[2]), 0)
    dy = np.maximum(np.maximum(r[1] - Y, Y - r[3]), 0)
    return np.hypot(dx, dy)


def _d_seg(X, Y, s):
    ax, ay, bx, by = s
    vx, vy = bx - ax, by - ay
    L = vx * vx + vy * vy
    if L < 1e-12:
        return np.hypot(X - ax, Y - ay)
    t = np.clip(((X - ax) * vx + (Y - ay) * vy) / L, 0, 1)
    return np.hypot(X - (ax + t * vx), Y - (ay + t * vy))


class Grid:
    def __init__(self, b, conns, netcls):
        self.b = b
        bb = b.GetBoardEdgesBoundingBox()
        self.ox, self.oy = bb.GetLeft() / MM - 1.0, bb.GetTop() / MM - 1.0
        self.W = int((bb.GetWidth() / MM + 2.0) / PITCH) + 2
        self.H = int((bb.GetHeight() / MM + 2.0) / PITCH) + 2
        ds = b.GetDesignSettings()
        self.edge = max(ds.m_CopperEdgeClearance, ds.m_MinClearance) / MM
        # one class per board is the case on the two target boards; the worst case is used if there are more
        self.w = max(v[0] for v in netcls.values())
        self.c = max(v[1] for v in netcls.values())
        self.w = float(os.environ.get("E136_W", self.w))
        self.c = float(os.environ.get("E136_C", self.c))
        # E148/E151: cell-grid rounding left wires up to 43 um short of the rule; lay them at rule + margin
        self.c += float(os.environ.get("PCB_PLAN_MARGIN_MM", "0.05"))
        vd = 0.0
        for n in netcls:
            k = ds.m_NetSettings.GetEffectiveNetClass(n)
            vd = max(vd, (k.GetViaDiameter() or 0) / MM)
        self.vd = vd or 0.8
        # E176: other nets' pads keep the solder-mask floor (pad_to_mask + 0.01) for wires and vias, as Freerouting's --mask-clearance does
        self.mask_floor = 0.0
        if os.environ.get("PCB_PLAN_MASK", "1") == "1":
            from router.fr_keepout import keepout as _ko
            self.mask_floor = _ko.mask_clearance_floor("(clearance %d)" % round(self.c * 1000), _ko.pad_to_mask_mm(os.environ.get("E136_INPUT", "")))
        self.pad_extra = max(0.0, self.mask_floor - self.c)
        self.vdrill = (ds.m_NetSettings.GetDefaultNetclass().GetViaDrill() or int(0.4 * MM)) / MM
        self.cnt = [np.zeros((self.H, self.W), np.int16) for _ in range(2)]    # track-centre blocked count per layer
        self.cntv = [np.zeros((self.H, self.W), np.int16) for _ in range(2)]   # via-centre blocked count per layer
        self.shapes = defaultdict(list)   # net -> [(layer, kind, geom, hw, extra)]
        self.pads = defaultdict(list)     # net -> [(x, y, layers, bbox)]
        self.vias = defaultdict(list)
        try:
            h2h = ds.m_HoleToHoleMin / MM
        except Exception:  # noqa: BLE001
            h2h = 0.25
        self.kv = max(1, int(math.ceil(max(self.vd + self.c, self.vdrill + h2h + 0.05) / PITCH - 1e-9)))
        self._load(conns)

    # --- shapes -------------------------------------------------------------
    def _apply(self, layer, kind, geom, hw, extra, sign):
        for cnt, need in ((self.cnt[layer], self.w / 2 + self.c), (self.cntv[layer], self.vd / 2 + self.c)):
            r = need + hw + extra
            if kind == "rect":
                x0, y0, x1, y1 = geom[0] - r, geom[1] - r, geom[2] + r, geom[3] + r
            elif kind == "seg":
                x0, y0, x1, y1 = min(geom[0], geom[2]) - r, min(geom[1], geom[3]) - r, max(geom[0], geom[2]) + r, max(geom[1], geom[3]) + r
            else:
                x0, y0, x1, y1 = geom[0] - r - geom[2], geom[1] - r - geom[2], geom[0] + r + geom[2], geom[1] + r + geom[2]
            ix0, ix1 = max(0, int((x0 - self.ox) / PITCH)), min(self.W, int((x1 - self.ox) / PITCH) + 2)
            iy0, iy1 = max(0, int((y0 - self.oy) / PITCH)), min(self.H, int((y1 - self.oy) / PITCH) + 2)
            if ix0 >= ix1 or iy0 >= iy1:
                continue
            X = self.ox + np.arange(ix0, ix1)[None, :] * PITCH
            Y = self.oy + np.arange(iy0, iy1)[:, None] * PITCH
            if kind == "rect":
                d = _d_rect(X, Y, geom)
            elif kind == "seg":
                d = _d_seg(X, Y, geom)
            else:
                d = np.maximum(np.hypot(X - geom[0], Y - geom[1]) - geom[2], 0)
            cnt[iy0:iy1, ix0:ix1] += sign * (d < r).astype(np.int16)

    def add(self, net, layer, kind, geom, hw=0.0, extra=0.0):
        self.shapes[net].append((layer, kind, geom, hw, extra))
        self._apply(layer, kind, geom, hw, extra, 1)

    def _load(self, conns):
        b = self.b
        for fp in b.GetFootprints():
            for pd in fp.Pads():
                n = pd.GetNetname()
                bb = pd.GetBoundingBox()
                rect = (bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM)
                lay = [i for i, L in enumerate(LAYERS) if pd.IsOnLayer(L)]
                p = pd.GetPosition()
                if not lay:
                    continue
                if pd.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                    dr = pd.GetDrillSize()
                    for i in lay:
                        self.add("", i, "circ", (p.x / MM, p.y / MM, max(dr.x, dr.y) / MM / 2), 0.0, max(0.0, 0.25 - self.c))
                    continue
                circ = pd.GetShape() == pcbnew.PAD_SHAPE_CIRCLE
                for i in lay:
                    if circ:
                        self.add(n, i, "circ", (p.x / MM, p.y / MM, bb.GetWidth() / MM / 2), 0.0, self.pad_extra if n else 0.0)
                    else:
                        self.add(n, i, "rect", rect, 0.0, self.pad_extra if n else 0.0)
                if n:
                    self.pads[n].append((p.x / MM, p.y / MM, lay, rect))
        # board edge and no-track rule areas
        for d in b.GetDrawings():
            if d.GetLayer() != pcbnew.Edge_Cuts or d.GetClass() != "PCB_SHAPE":
                continue
            ex = max(0.0, self.edge - self.c)
            if d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                a, e = d.GetStart(), d.GetEnd()
                segs = [(a.x / MM, a.y / MM, e.x / MM, e.y / MM)]
            else:
                pts = d.GetPolyShape().Outline(0) if d.GetShape() == pcbnew.SHAPE_T_POLY else None
                if pts is not None:
                    P = [(pts.CPoint(i).x / MM, pts.CPoint(i).y / MM) for i in range(pts.PointCount())]
                    segs = [(P[i][0], P[i][1], P[(i + 1) % len(P)][0], P[(i + 1) % len(P)][1]) for i in range(len(P))]
                else:   # rect/circle/arc: approximate by the bounding box edges
                    bb = d.GetBoundingBox()
                    l, t, r, bt = bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM
                    segs = [(l, t, r, t), (r, t, r, bt), (r, bt, l, bt), (l, bt, l, t)]
            for s in segs:
                for i in (0, 1):
                    self.add("", i, "seg", s, 0.0, ex)
        for z in b.Zones():
            if z.GetIsRuleArea() and z.GetDoNotAllowTracks():
                bb = z.GetBoundingBox()
                for i, L in enumerate(LAYERS):
                    if z.IsOnLayer(L):
                        self.add("", i, "rect", (bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM), 0.0, -(self.w / 2 + self.c))
        # cells outside the board outline are walls: rely on the edge dilation (all endpoints are inside)

    # --- search ---------------------------------------------------------------
    def cell(self, x, y):
        return int(round((y - self.oy) / PITCH)), int(round((x - self.ox) / PITCH))

    def xy(self, iy, ix):
        return self.ox + ix * PITCH, self.oy + iy * PITCH

    def pad_layers(self, net, xy):
        for (x, y, lay, rect) in self.pads[net]:
            if math.dist((x, y), xy) < 0.05:
                return lay
        return []

    def endpoint_cells(self, net, xy, free):
        """free cells (layer, iy, ix) inside the pad at xy on its layers; (pad_layers, [cells])."""
        best = None
        for (x, y, lay, rect) in self.pads[net]:
            if math.dist((x, y), xy) < 0.05:
                best = (x, y, lay, rect)
                break
        if best is None:
            return None, []
        x, y, lay, rect = best
        cells = []
        iy0, ix0 = self.cell(rect[0], rect[1])
        iy1, ix1 = self.cell(rect[2], rect[3])
        for L in lay:
            for iy in range(min(iy0, iy1) - 1, max(iy0, iy1) + 2):
                for ix in range(min(ix0, ix1) - 1, max(ix0, ix1) + 2):
                    if 0 <= iy < self.H and 0 <= ix < self.W and free(L, iy, ix):
                        cx, cy = self.xy(iy, ix)
                        if rect[0] - 0.05 <= cx <= rect[2] + 0.05 and rect[1] - 0.05 <= cy <= rect[3] + 0.05:
                            cells.append((L, iy, ix))
        cells.sort(key=lambda c: math.dist(self.xy(c[1], c[2]), (x, y)))
        return (x, y), cells[:12]

    def route(self, net, a, b_, vias, lattice, margin, cap):
        """A* from pad a to pad b_ (mm). Returns (path [(layer, iy, ix)], pa, pb, reason)."""
        own = list(self.shapes[net])
        for s in own:
            self._apply(s[0], s[1], s[2], s[3], s[4], -1)
        try:
            xs = [a[0], b_[0]]
            ys = [a[1], b_[1]]
            iy0, ix0 = self.cell(min(xs) - margin, min(ys) - margin)
            iy1, ix1 = self.cell(max(xs) + margin, max(ys) + margin)
            iy0, ix0, iy1, ix1 = max(0, iy0), max(0, ix0), min(self.H - 1, iy1), min(self.W - 1, ix1)
            h, w = iy1 - iy0 + 1, ix1 - ix0 + 1
            frees = [(self.cnt[L][iy0:iy1 + 1, ix0:ix1 + 1] == 0) for L in range(2)]
            vok = [(self.cntv[L][iy0:iy1 + 1, ix0:ix1 + 1] == 0) for L in range(2)]
            fr = lambda L, iy, ix: iy0 <= iy <= iy1 and ix0 <= ix <= ix1 and frees[L][iy - iy0, ix - ix0]
            pa, ca = self.endpoint_cells(net, a, fr)
            pb, cb = self.endpoint_cells(net, b_, fr)
            if not ca or not cb:
                return None, pa, pb, "pad boxed" if (pa and pb) else "no pad"
            goal = {c for c in cb}
            gx, gy = self.xy(*cb[0][1:])
            n = 2 * h * w
            g = np.full(n, np.inf, np.float32)
            par = np.full(n, -1, np.int32)
            done = bytearray(n)
            heap = []
            idx = lambda L, iy, ix: (L * h + (iy - iy0)) * w + (ix - ix0)
            for c in ca:
                i = idx(*c)
                g[i] = 0
                heapq.heappush(heap, (0.0, i))
            gl = {idx(*c) for c in cb}
            fz = [f.ravel() for f in frees]
            vz = [v.ravel() for v in vok]
            exp = 0
            hh = lambda iy, ix: (lambda dx, dy: (max(dx, dy) + 0.4142 * min(dx, dy)))(abs(ix - self.cell(gx, gy)[1]), abs(iy - self.cell(gx, gy)[0]))
            gcy, gcx = self.cell(gx, gy)
            kv = self.kv
            found = None
            while heap:
                f, i = heapq.heappop(heap)
                if done[i]:
                    continue
                done[i] = True
                gi = g[i]
                if i in gl:
                    found = i
                    break
                exp += 1
                if exp > cap:
                    return None, pa, pb, "cap"
                L, rem = divmod(i, h * w)
                y, x = divmod(rem, w)
                iy, ix = y + iy0, x + ix0
                for dx, dy, cst in DIRS:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and fz[L][ny * w + nx]:
                        if dx and dy and not (fz[L][y * w + nx] and fz[L][ny * w + x]):
                            continue
                        j = (L * h + ny) * w + nx
                        ng = gi + cst
                        if ng < g[j]:
                            g[j] = ng
                            par[j] = i
                            hx, hy = abs(nx + ix0 - gcx), abs(ny + iy0 - gcy)
                            heapq.heappush(heap, (ng + max(hx, hy) + 0.4142 * min(hx, hy), j))
                if vias and fz[1 - L][rem] and vz[L][rem] and vz[1 - L][rem] and (not lattice or (ix % kv == 0 and iy % kv == 0)):
                    j = ((1 - L) * h) * w + rem
                    ng = gi + VIA_COST
                    if ng < g[j]:
                        g[j] = ng
                        par[j] = i
                        hx, hy = abs(ix - gcx), abs(iy - gcy)
                        heapq.heappush(heap, (ng + max(hx, hy) + 0.4142 * min(hx, hy), j))
            if found is None:
                return None, pa, pb, "no path"
            path = []
            i = found
            while i >= 0:
                L, rem = divmod(i, h * w)
                y, x = divmod(rem, w)
                path.append((L, y + iy0, x + ix0))
                i = par[i]
            path.reverse()
            return path, pa, pb, "ok"
        finally:
            for s in own:
                self._apply(s[0], s[1], s[2], s[3], s[4], 1)

    # --- laying ---------------------------------------------------------------
    def lay(self, net, path, pa, pb):
        """add tracks/vias to the board and the obstacle rasters. Returns (n_tracks, n_vias)."""
        b = self.b
        ni = b.FindNet(net)
        P = lambda x, y: pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM)))
        pts = [(self.xy(iy, ix), L) for (L, iy, ix) in path]
        # merge collinear runs
        runs = []   # (layer, [points])
        for (xy, L) in pts:
            if runs and runs[-1][0] == L:
                runs[-1][1].append(xy)
            else:
                runs.append((L, [xy]))
        nt = nv = 0
        for k, (L, ps) in enumerate(runs):
            if k == 0:
                ps = [pa] + ps
            if k == len(runs) - 1:
                ps = ps + [pb]
            out = [ps[0]]
            for i in range(1, len(ps) - 1):
                u = (ps[i][0] - out[-1][0], ps[i][1] - out[-1][1])
                v = (ps[i + 1][0] - ps[i][0], ps[i + 1][1] - ps[i][1])
                if abs(u[0] * v[1] - u[1] * v[0]) > 1e-9 * (1 + abs(u[0]) + abs(u[1])) or (u[0] * v[0] + u[1] * v[1]) < 0:
                    out.append(ps[i])
            out.append(ps[-1])
            for s, e in zip(out, out[1:]):
                if math.dist(s, e) < 1e-6:
                    continue
                t = pcbnew.PCB_TRACK(b)
                t.SetStart(P(*s))
                t.SetEnd(P(*e))
                t.SetLayer(LAYERS[L])
                t.SetWidth(int(round(self.w * MM)))
                t.SetNet(ni)
                b.Add(t)
                self.add(net, L, "seg", (s[0], s[1], e[0], e[1]), self.w / 2)
                nt += 1
            if k:
                x, y = runs[k][1][0]
                if any(math.dist((x, y), q) < 1e-6 for q in self.vias[net]):
                    continue   # the net already has a via here
                self.vias[net].append((x, y))
                v =pcbnew.PCB_VIA(b)
                v.SetPosition(P(x, y))
                v.SetNet(ni)
                v.SetWidth(int(round(self.vd * MM)))
                v.SetDrill(int(round(self.vdrill * MM)))
                b.Add(v)
                for LL in (0, 1):
                    self.add(net, LL, "circ", (x, y, self.vd / 2))
                nv += 1
        return nt, nv


def plan(in_pcb, out_pcb, required=None, budget_s=None, log=None):
    t0 = time.monotonic()
    os.environ["E136_INPUT"] = str(in_pcb)
    d = plan_input.load(in_pcb, required)
    b = pcbnew.LoadBoard(str(in_pcb))
    g = Grid(b, d["conns"], d["netcls"])
    conns = [c for c in d["conns"] if c["net"]]
    conns.sort(key=lambda c: math.dist(c["a"], c["b"]))
    if os.environ.get("E157_SEED"):   # E157 (default off): bundles = connections between the same two parts, shuffled by seed; inside a bundle shortest first
        import random
        pos = {}
        for fp in b.GetFootprints():
            for pd in fp.Pads():
                p_ = pd.GetPosition()
                pos[(round(p_.x / 1e6, 3), round(p_.y / 1e6, 3))] = fp.GetReference()

        def _ref(xy):
            return pos.get((round(xy[0], 3), round(xy[1], 3)), "?")
        grp = defaultdict(list)
        for c in conns:
            grp[frozenset((_ref(c["a"]), _ref(c["b"])))].append(c)
        keys = sorted(grp, key=lambda k: sorted(k))
        random.Random(int(os.environ["E157_SEED"])).shuffle(keys)
        conns = [c for k in keys for c in grp[k]]
        os.environ["E157_BUNDLES"] = str(sum(1 for k in keys if len(grp[k]) >= 2))
    conns = conns[:int(os.environ.get("E136_LIMIT", "100000"))]
    st = {"connections": len(conns), "pass1": 0, "pass2_lattice": 0, "pass2_alone": 0, "left": 0, "vias": 0, "tracks": 0,
          "fail": defaultdict(int), "w": g.w, "clearance": g.c, "via_d": g.vd, "pitch": PITCH, "lattice_cells": g.kv, "mask_floor": g.mask_floor}
    left = []
    if os.environ.get("E199_LIST"):   # E199 (default off): connections in this JSON list [{net,a,b}] are laid first, vias allowed (as pass 2); a failure goes on to pass 1 as usual
        want = json.load(open(os.environ["E199_LIST"]))
        key = {(w["net"], round(w["a"][0], 2), round(w["a"][1], 2), round(w["b"][0], 2), round(w["b"][1], 2)) for w in want}
        key |= {(w["net"], round(w["b"][0], 2), round(w["b"][1], 2), round(w["a"][0], 2), round(w["a"][1], 2)) for w in want}
        pre, rest = [], []
        for c in conns:
            k = (c["net"], round(c["a"][0], 2), round(c["a"][1], 2), round(c["b"][0], 2), round(c["b"][1], 2))
            (pre if k in key else rest).append(c)
        st["e199_listed"] = len(want)
        st["e199_matched"] = len(pre)
        st["e199_laid"] = 0
        conns = []
        for c in pre:
            done = False
            for lat in (True, False):
                path, pa, pb, why = g.route(c["net"], c["a"], c["b"], True, lat, 8.0, 80000)
                if path:
                    nt, nv = g.lay(c["net"], path, pa, pb)
                    st["e199_laid"] += 1
                    st["vias"] += nv
                    st["tracks"] += nt
                    done = True
                    break
            if not done:
                conns.append(c)
        conns = rest + conns
    for c in conns:
        if budget_s and time.monotonic() - t0 > 0.6 * budget_s:
            c["why1"] = "time"
            left.append(c)
            continue
        ok = False
        why = "layers differ"
        la, lb = g.pad_layers(c["net"], c["a"]), g.pad_layers(c["net"], c["b"])
        for margin, cap in (((8.0, 80000), (25.0, 200000)) if set(la) & set(lb) else ()):
            path, pa, pb, why = g.route(c["net"], c["a"], c["b"], False, False, margin, cap)
            if path:
                nt, nv = g.lay(c["net"], path, pa, pb)
                st["pass1"] += 1
                st["tracks"] += nt
                ok = True
                break
            if why in ("pad boxed", "no pad"):
                break
        if not ok:
            c["why1"] = why
            left.append(c)
    st["pass1_s"] = round(time.monotonic() - t0, 1)
    still = []
    for c in left:
        if budget_s and time.monotonic() - t0 > budget_s:
            c.setdefault("why1", "time")
            st["fail"]["time"] += 1
            still.append(c)
            continue
        ok = False
        for lat in (True, False):
            for margin, cap in ((8.0, 80000), (25.0, 200000)):
                path, pa, pb, why = g.route(c["net"], c["a"], c["b"], True, lat, margin, cap)
                if path:
                    nt, nv = g.lay(c["net"], path, pa, pb)
                    st["pass2_lattice" if lat else "pass2_alone"] += 1
                    st["vias"] += nv
                    st["tracks"] += nt
                    ok = True
                    break
                if why in ("pad boxed", "no pad"):
                    break
            if ok or why in ("pad boxed", "no pad"):
                break
        if not ok:
            st["fail"][c["why1"] + "/" + why] += 1
            still.append(c)
    st["left"] = len(still)
    st["bundles2"] = int(os.environ.get("E157_BUNDLES", "-1"))
    st["fail"] = dict(st["fail"])
    st["time_s"] = round(time.monotonic() - t0, 1)
    pcbnew.SaveBoard(str(out_pcb), b)
    return st


if __name__ == "__main__":   # python3 -m router.fr_keepout.e136 <in.kicad_pcb> <out.kicad_pcb> <required.json|-> <budget_s>
    import sys
    a = sys.argv[1:]
    print(json.dumps(plan(a[0], a[1], None if a[2] == "-" else a[2], float(a[3]))))
