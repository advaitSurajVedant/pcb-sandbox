"""Bundle core board model (pcb-bcvs step 1). Pure python on top of plan_input.load() output (mm units).

Rule set: pitch = worst-case track width + worst-case clearance over the board's net classes, so one lane
spacing is legal for any class pair. The coarse grid (cell = 4 pitches) holds per-layer side capacities in lanes;
obstacles are pads, existing copper, keep-outs and the board edge.
"""
import os

from router.fr_keepout import coarse_grid
from router.fr_keepout import lanes as _L


class KeptLayer(list):
    """List of (a, b, net) wires plus a hash grid over their bounding boxes: near() returns only wires whose box
    comes within a margin of a query box (superset of those that can violate; callers still run the exact test)."""
    CELL = 2.0

    def __init__(self, *a):
        super().__init__(*a)
        self.grid = {}
        for i, it in enumerate(self):
            self._ins(i, it)

    def _ins(self, i, it):
        C = self.CELL
        (ax, ay), (bx, by) = it[0], it[1]
        for gx in range(int(min(ax, bx) // C), int(max(ax, bx) // C) + 1):
            for gy in range(int(min(ay, by) // C), int(max(ay, by) // C) + 1):
                self.grid.setdefault((gx, gy), []).append(i)

    def extend(self, items):
        for it in items:
            self.append(it)

    def append(self, it):
        super().append(it)
        self._ins(len(self) - 1, it)

    def truncate(self, n):
        """E103: drop the wires after the first n (undo of a lane's pad via); the hash grid loses their indices."""
        del self[n:]
        for k, v in list(self.grid.items()):
            v2 = [i for i in v if i < n]
            if v2:
                self.grid[k] = v2
            else:
                del self.grid[k]

    def near(self, x0, y0, x1, y1, m):
        C = self.CELL
        gx0, gx1 = int((min(x0, x1) - m) // C), int((max(x0, x1) + m) // C)
        gy0, gy1 = int((min(y0, y1) - m) // C), int((max(y0, y1) + m) // C)
        g = self.grid
        if gx0 == gx1 and gy0 == gy1:
            return [self[i] for i in g.get((gx0, gy0), ())]
        seen = set()
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
                seen.update(g.get((gx, gy), ()))
        return [self[i] for i in seen]


class KeptDict(dict):
    def setdefault(self, k, d=None):
        if k not in self:
            self[k] = KeptLayer()
        return self[k]

    def near(self, layer, x0, y0, x1, y1, m):
        kl = self.get(layer)
        return kl.near(x0, y0, x1, y1, m) if kl else ()


MASK_PADS_ONLY = 'vias'  # 'vias': mask margin only for vias; 'pads': for tracks vs pads too; False: old.  E088: mask margin only against pads
MASK_TRACK_PAD = os.environ.get("PCB_E096", "0") == "1"  # E096: track-to-foreign-pad gap = mask margin + 0.01 (the DSN's floor), no mask bridge
OWN_CLASSES = True  # E088: width/clearance from the bus nets' own classes


class Checker(_L.Checker):
    """fr_keepout's checker with the clearance raised to twice the board's pad-to-mask margin (+0.01 mm), so no
    solder_mask_bridge error appears between core copper and a foreign pad."""

    def __init__(self, d, edge_gap=None):
        super().__init__(d, edge_gap)
        self.kept = KeptDict()
        if d.get("padvia_rects"):  # E103: pad vias are pads on every layer
            self.pads = list(d["obstacles"]) + d["padvia_rects"]
        self.padnet = None  # E074: net name of each pad (same-net copper is no obstacle); None = off
        self.padc = {}  # E074: pad index -> its own clearance where the board's rules loosen it (fine-pitch parts); {} = off
        m = d.get("mask_mm", 0.0)
        # E088: the mask margin raises the clearance to pads only; track-to-track keeps the rule clearance
        self.cv = max(self.c, 2 * m + 0.01)  # via mask openings vs pad openings
        self.cp = self.cv if MASK_PADS_ONLY == 'pads' else self.c
        if MASK_TRACK_PAD:
            self.cp = max(self.c, m + 0.01)
        if not MASK_PADS_ONLY and 2 * m + 0.01 > self.c:
            self.c = 2 * m + 0.01
            self.cp = self.c
        if edge_gap is None:
            self.gap = max(max(self.cp, 0.3), d.get("edge_mm", 0.0) + 0.01) + self.w / 2

LAYERS = ["F.Cu", "B.Cu"]


def rule_pitch(d):
    ck = Checker(d)
    return ck.w + ck.c


def build_grid(d, layers=LAYERS, cell_pitches=4):
    pitch = rule_pitch(d)
    g = coarse_grid.CoarseGrid(d["bbox"], cell_pitches * pitch, pitch, layers)
    g.add_board(d, layers)
    return g


def side_mid(g, key):
    kind, _, ix, iy = key
    c = g.cell
    if kind == "h":
        return (g.x0 + (ix + 1) * c, g.y0 + (iy + 0.5) * c)
    return (g.x0 + (ix + 0.5) * c, g.y0 + (iy + 1) * c)


def exempt_hit(rect, exempt):
    """True when an exempt end point is the centre area of this pad rect (inside, within 30% of its half-extents
    from the centre): a pad that merely overlaps the end point's pad is an obstacle, not an exemption."""
    cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
    hx, hy = max((rect[2] - rect[0]) * 0.3, 0.05), max((rect[3] - rect[1]) * 0.3, 0.05)
    return any(abs(e[0] - cx) <= hx and abs(e[1] - cy) <= hy for e in exempt)


def _violations(self, poly, layer, net, exempt=()):
    n = 0
    x0, y0, x1, y1 = self.bbox
    r = self.w / 2 + self.cp
    for p in poly:
        if not (x0 + self.gap <= p[0] <= x1 - self.gap and y0 + self.gap <= p[1] <= y1 - self.gap):
            n += 1
    for a, b in zip(poly, poly[1:]):
        sx0, sx1 = (a[0], b[0]) if a[0] <= b[0] else (b[0], a[0])
        sy0, sy1 = (a[1], b[1]) if a[1] <= b[1] else (b[1], a[1])
        lx0, ly0, hx1, hy1 = sx0 - r, sy0 - r, sx1 + r, sy1 + r
        for pi, (rect, ly) in enumerate(self.pads):
            if rect[0] > hx1 or rect[2] < lx0 or rect[1] > hy1 or rect[3] < ly0:
                continue  # exact: distance >= r outside the segment box grown by r
            if ly and layer not in ly:
                continue
            if exempt_hit(rect, exempt):
                continue
            if self.padnet and self.padnet[pi] == net:
                continue
            if _L.seg_rect(a, b, rect) < (self.w / 2 + self.padc[pi] if pi in self.padc else r):
                n += 1
        for rect, ly in self.keep:
            if layer in ly and _L.seg_rect(a, b, rect) < self.w / 2:
                n += 1
        for e in self.edges:
            if _L.seg_seg(a, b, (e[0], e[1]), (e[2], e[3])) < self.gap:
                n += 1
        M = self.w + self.c
        for c, e, onet in self.kept.near(layer, a[0], a[1], b[0], b[1], M):
            need = M if onet != net else self.w
            if _L.seg_seg(a, b, c, e) < need - 1e-6:
                n += 1
    return n


Checker.violations = _violations


def via_dims(pro_path, minima):
    """(diameter, drill) mm of the default net class's via, raised to the board minima; None if unreadable."""
    import json
    try:
        pro = json.loads(open(pro_path).read())
        dflt = [c for c in pro["net_settings"]["classes"] if c.get("name") == "Default"][0]
        dia, dr = float(dflt["via_diameter"]), float(dflt["via_drill"])
    except Exception:
        return None
    dia = max(dia, minima.get("min_via_diameter", 0) + 0.01)
    try:  # a drill at exactly the minimum is rounded below it on the way through Freerouting
        mh = float(pro["board"]["design_settings"]["rules"]["min_through_hole_diameter"])
        if dr < mh + 0.01:
            dr = mh + 0.01
    except Exception:
        pass
    return (dia, dr)
