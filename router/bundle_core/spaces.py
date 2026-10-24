"""Separate usable free spaces per copper layer (E061), the same rule as eval/structure.py's open_spaces:
free = (board area shrunk by c) minus (copper grown by c); usable = free opened by a disc of w/2 (what still holds a wire
of width w at gap c); the count = separate usable parts. Raster version (numpy/scipy, runs under the core's python):
cell RES mm, at most MAX_CELLS cells per layer. Board area = the bounding box of d (the core has no outline polygon)."""
import math

import numpy as np
from scipy import ndimage as ndi

MAX_CELLS = 6e6
MIN_RES = float(__import__("os").environ.get("E061_RES", "0.05"))


def _disc(r):
    n = max(1, int(r))
    y, x = np.ogrid[-n:n + 1, -n:n + 1]
    return (x * x + y * y) <= n * n + 0.5


def pads_from_board(path):
    """[(points mm, [copper layer names])] of every pad's true copper outline (KiCad's own polygon), via pcbnew."""
    import pcbnew
    b = pcbnew.LoadBoard(str(path))
    out = []
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            ly = [b.GetLayerName(l) for l in pd.GetLayerSet().Seq() if pcbnew.IsCopperLayer(l)]
            if pd.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                ly = ["F.Cu", "B.Cu"]
            if not ly:
                continue
            o = pd.GetEffectivePolygon(pcbnew.F_Cu if "F.Cu" in ly else pcbnew.B_Cu).Outline(0)
            out.append(([(o.CPoint(i).x / 1e6, o.CPoint(i).y / 1e6) for i in range(o.PointCount())], ly))
    return out


def outline_from_board(path):
    """KiCad's own board polygon [{outer, holes}] (the call the scorer uses); None when the outline does not close."""
    import pcbnew
    b = pcbnew.LoadBoard(str(path))
    ps = pcbnew.SHAPE_POLY_SET()
    if not b.GetBoardPolygonOutlines(ps):
        return None

    def pts(ch):
        return [(ch.CPoint(j).x / 1e6, ch.CPoint(j).y / 1e6) for j in range(ch.PointCount())]
    return [{"outer": pts(ps.Outline(i)), "holes": [pts(ps.Hole(i, h)) for h in range(ps.HoleCount(i))]}
            for i in range(ps.OutlineCount())]


class Spaces:
    def __init__(self, d, layers=("F.Cu", "B.Cu"), pads=None, outline=None):
        x0, y0, x1, y1 = d["bbox"]
        self.c, self.w = d["clearance"], d["width"]
        self.layers = list(layers)
        res = max(MIN_RES, math.sqrt(max(x1 - x0, 1e-6) * max(y1 - y0, 1e-6) / MAX_CELLS))
        self.res, self.x0, self.y0 = res, x0, y0
        self.nx, self.ny = int(math.ceil((x1 - x0) / res)) + 1, int(math.ceil((y1 - y0) / res)) + 1
        self.blk = {}
        c = self.c
        for L in self.layers:
            m = np.zeros((self.ny, self.nx), bool)
            # outside the board area shrunk by c
            self._rect(m, (x0 - 1, y0 - 1, x1 + 1, y0 + c))
            self._rect(m, (x0 - 1, y1 - c, x1 + 1, y1 + 1))
            self._rect(m, (x0 - 1, y0 - 1, x0 + c, y1 + 1))
            self._rect(m, (x1 - c, y0 - 1, x1 + 1, y1 + 1))
            self.blk[L] = m
        if outline:
            edge = self._outline_blocked(outline, c)
            for L in self.layers:
                self.blk[L] |= edge
        if pads is None:
            for rect, ly in d.get("obstacles", ()):
                for L in (ly or self.layers):
                    if L in self.blk:
                        self._rect(self.blk[L], rect, c)
        else:
            for pts, ly in pads:
                self._polygon(pts, [L for L in ly if L in self.blk], c)
        for sx1, sy1, sx2, sy2, w, ly in d.get("segments", ()):
            if ly in self.blk:
                self._cap(self.blk[ly], (sx1, sy1), (sx2, sy2), w / 2 + c)
        for x1_, y1_, x2_, y2_ in ([] if outline else d.get("edges", ())):
            for L in self.layers:
                self._cap(self.blk[L], (x1_, y1_), (x2_, y2_), c)
        self.se = _disc(self.w / 2 / res)

    # ---- rasterising
    def _ix(self, x):
        return (x - self.x0) / self.res

    def _iy(self, y):
        return (y - self.y0) / self.res

    def _rect(self, m, rect, grow=0.0):
        xa, ya, xb, yb = rect[0] - grow, rect[1] - grow, rect[2] + grow, rect[3] + grow
        i0, i1 = max(0, int(math.ceil(self._ix(xa) - 0.5))), min(self.nx, int(math.floor(self._ix(xb) + 0.5)) + 1)
        j0, j1 = max(0, int(math.ceil(self._iy(ya) - 0.5))), min(self.ny, int(math.floor(self._iy(yb) + 0.5)) + 1)
        if i1 > i0 and j1 > j0:
            m[j0:j1, i0:i1] = True

    def _outline_blocked(self, polys, c):
        from PIL import Image, ImageDraw
        im = Image.new("1", (self.nx, self.ny), 0)
        dr = ImageDraw.Draw(im)
        for q in polys:
            dr.polygon([(self._ix(x), self._iy(y)) for x, y in q["outer"]], fill=1)
            for h in q["holes"]:
                dr.polygon([(self._ix(x), self._iy(y)) for x, y in h], fill=0)
        inside = ndi.binary_erosion(np.array(im, bool), structure=_disc(c / self.res), border_value=0)
        return ~inside

    def _polygon(self, pts, layers, grow):
        from PIL import Image, ImageDraw
        if len(pts) < 3 or not layers:
            return
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        g = int(math.ceil(grow / self.res)) + 2
        i0, i1 = max(0, int(self._ix(min(xs))) - g), min(self.nx, int(self._ix(max(xs))) + g + 2)
        j0, j1 = max(0, int(self._iy(min(ys))) - g), min(self.ny, int(self._iy(max(ys))) + g + 2)
        if i1 <= i0 or j1 <= j0:
            return
        im = Image.new("1", (i1 - i0, j1 - j0), 0)
        ImageDraw.Draw(im).polygon([(self._ix(x) - i0, self._iy(y) - j0) for x, y in pts], fill=1)
        m = ndi.binary_dilation(np.array(im, bool), structure=_disc(grow / self.res))
        for L in layers:
            self.blk[L][j0:j1, i0:i1] |= m

    def _cap(self, m, a, b, r):
        ax, ay, bx, by = self._ix(a[0]), self._iy(a[1]), self._ix(b[0]), self._iy(b[1])
        rr = r / self.res
        i0, i1 = max(0, int(min(ax, bx) - rr - 1)), min(self.nx, int(max(ax, bx) + rr + 2))
        j0, j1 = max(0, int(min(ay, by) - rr - 1)), min(self.ny, int(max(ay, by) + rr + 2))
        if i1 <= i0 or j1 <= j0:
            return
        X, Y = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1))
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = np.zeros_like(X, float) if L2 == 0 else np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0, 1)
        m[j0:j1, i0:i1] |= (X - ax - t * dx) ** 2 + (Y - ay - t * dy) ** 2 <= rr * rr

    # ---- copper
    def add_poly(self, poly, layer, width):
        if layer in self.blk:
            m = self.blk[layer]
            for a, b in zip(poly, poly[1:]):
                self._cap(m, a, b, width / 2 + self.c)

    def add_via(self, x, y, dia):
        for L in self.layers:
            self._cap(self.blk[L], (x, y), (x, y), dia / 2 + self.c)

    # ---- counting
    def _count(self, free):
        usable = ndi.binary_opening(free, structure=self.se)
        _, n = ndi.label(usable)
        return n

    def count(self, layer):
        return self._count(~self.blk[layer])

    def total(self):
        return sum(self.count(L) for L in self.layers)

    def window_count(self, layer, polys, width, margin=3.0):
        """(before, after) separate usable parts inside the window round polys, for a lane of `width` on `layer`."""
        pts = [p for pl in polys for p in pl]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        mg = margin + width + self.c
        i0, i1 = max(0, int(self._ix(min(xs) - mg))), min(self.nx, int(self._ix(max(xs) + mg)) + 2)
        j0, j1 = max(0, int(self._iy(min(ys) - mg))), min(self.ny, int(self._iy(max(ys) + mg)) + 2)
        full = self.blk[layer]
        before = self._count(~full[j0:j1, i0:i1])
        tmp = np.zeros_like(full[j0:j1, i0:i1])
        for pl in polys:
            for a, b in zip(pl, pl[1:]):
                sub = Spaces.__new__(Spaces)
                sub.__dict__.update(self.__dict__)
                sub.x0, sub.y0, sub.nx, sub.ny = self.x0 + i0 * self.res, self.y0 + j0 * self.res, i1 - i0, j1 - j0
                sub._cap(tmp, a, b, width / 2 + self.c)
        after = self._count(~(full[j0:j1, i0:i1] | tmp))
        return before, after
