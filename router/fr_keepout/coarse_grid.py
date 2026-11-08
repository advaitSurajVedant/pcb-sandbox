"""Coarse routing grid with capacities (pcb-fpxu step 1). Pure python, mm units.

Cells are `cell` mm square (about 4 lane pitches). Each shared cell side carries, per layer, a capacity =
floor(free width / pitch), where free width = cell size minus the union of obstacle spans (inflated by
clearance) crossing that side. Side "h" at (ix, iy): between cells (ix, iy) and (ix+1, iy), spanning y of
row iy; side "v" at (ix, iy): between (ix, iy) and (ix, iy+1), spanning x of column ix.
"""
import math


def _union_len(ivs, lo, hi):
    tot, cur = 0.0, lo
    for a, b in sorted(ivs):
        a, b = max(a, lo), min(b, hi)
        if b <= a:
            continue
        if a > cur:
            cur = a
        if b > cur:
            tot += b - cur
            cur = b
    return tot


class CoarseGrid:
    def __init__(self, bbox, cell, pitch, layers):
        self.x0, self.y0, x1, y1 = bbox
        self.cell, self.pitch, self.layers = cell, pitch, list(layers)
        self.nx = max(1, math.ceil((x1 - self.x0) / cell))
        self.ny = max(1, math.ceil((y1 - self.y0) / cell))
        self._blk = {}
        self.refs = {}   # E448: side key -> refs of the parts whose pads block it

    def cell_of(self, x, y):
        return (min(self.nx - 1, max(0, int((x - self.x0) // self.cell))),
                min(self.ny - 1, max(0, int((y - self.y0) // self.cell))))

    def add_obstacle(self, rect, layers, inflate=0.0, ref=None):
        """rect=(xmin, ymin, xmax, ymax): blocks every cell side it crosses on `layers`."""
        xa, ya, xb, yb = rect[0] - inflate, rect[1] - inflate, rect[2] + inflate, rect[3] + inflate
        c = self.cell
        for ix in range(max(0, int((xa - self.x0) // c) - 1), min(self.nx - 1, int((xb - self.x0) // c) + 1)):
            lx = self.x0 + (ix + 1) * c
            if not (xa <= lx <= xb):
                continue
            for iy in range(max(0, int((ya - self.y0) // c)), min(self.ny, int((yb - self.y0) // c) + 1)):
                for l in layers:
                    self._blk.setdefault(("h", l, ix, iy), []).append((ya, yb))
                    if ref:
                        self.refs.setdefault(("h", l, ix, iy), set()).add(ref)
        for iy in range(max(0, int((ya - self.y0) // c) - 1), min(self.ny - 1, int((yb - self.y0) // c) + 1)):
            ly = self.y0 + (iy + 1) * c
            if not (ya <= ly <= yb):
                continue
            for ix in range(max(0, int((xa - self.x0) // c)), min(self.nx, int((xb - self.x0) // c) + 1)):
                for l in layers:
                    self._blk.setdefault(("v", l, ix, iy), []).append((xa, xb))
                    if ref:
                        self.refs.setdefault(("v", l, ix, iy), set()).add(ref)

    def add_segment(self, x1, y1, x2, y2, width, layers, inflate=0.0):
        """A track (or board-edge line) as small boxes along it, so diagonals do not block their whole bbox."""
        n = max(1, int(math.hypot(x2 - x1, y2 - y1) / (self.cell / 4)) + 1)
        h = width / 2
        for k in range(n + 1):
            t = k / n
            x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            self.add_obstacle((x - h, y - h, x + h, y + h), layers, inflate)

    def add_board(self, d, layers, inflate=None):
        """Load every obstacle class of plan_input.load() output: pads, tracks, keepouts, board edge."""
        inf = d["clearance"] if inflate is None else inflate
        refs = d.get("obst_ref") or []
        for i, (rect, ly) in enumerate(d["obstacles"]):
            self.add_obstacle(rect, ly or layers, inf, refs[i] if i < len(refs) else None)
        for x1, y1, x2, y2, w, ly in d.get("segments", ()):
            if ly in layers:
                self.add_segment(x1, y1, x2, y2, w, [ly], inf)
        for rect, ly in d.get("keepouts", ()):
            self.add_obstacle(rect, [l for l in ly if l in layers] or layers, 0.0)
        for x1, y1, x2, y2 in d.get("edges", ()):
            self.add_segment(x1, y1, x2, y2, 0.1, layers, inf)

    def capacity(self, kind, layer, ix, iy):
        """Lanes that fit through the side; 0 outside the grid."""
        if kind == "h":
            if not (0 <= ix < self.nx - 1 and 0 <= iy < self.ny):
                return 0
            lo = self.y0 + iy * self.cell
        else:
            if not (0 <= ix < self.nx and 0 <= iy < self.ny - 1):
                return 0
            lo = self.x0 + ix * self.cell
        free = self.cell - _union_len(self._blk.get((kind, layer, ix, iy), ()), lo, lo + self.cell)
        return max(0, int(free / self.pitch + 1e-9))

    def neighbours(self, ix, iy):
        """(jx, jy, kind, sx, sy): neighbour cell and the side's key."""
        out = []
        if ix + 1 < self.nx:
            out.append((ix + 1, iy, "h", ix, iy))
        if ix > 0:
            out.append((ix - 1, iy, "h", ix - 1, iy))
        if iy + 1 < self.ny:
            out.append((ix, iy + 1, "v", ix, iy))
        if iy > 0:
            out.append((ix, iy - 1, "v", ix, iy - 1))
        return out
