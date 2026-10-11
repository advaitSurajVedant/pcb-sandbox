"""Board geometry from a parsed .kicad_pcb tree (eval.sexpr): pads, copper items, outline box, lengths.

Units are mm in KiCad board coordinates (y grows downward). A footprint at (fx, fy, a) maps a local point
(x, y) to (fx + x cos a + y sin a, fy - x sin a + y cos a); pad angles in the file are absolute (they already
include the footprint rotation). Both facts are checked by eval/tests/test_geom.py on demo boards.
A pad's (x, y) is its hole (KiCad's pad position). Its copper shape is centred at Pad.centre(): the hole plus
the pad's (drill ... (offset dx dy)) turned by the pad angle, as KiCad's PAD::ShapePos.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from eval import sexpr
from eval.integrity import _layer_match, _net_name, _NUM
from eval.sexpr import Q

COPPER_KINDS = ("segment", "arc", "via")
FILL_KINDS = ("filled_polygon", "fill_segments", "filled_segments")
EPS = 1e-6


def netmap(tree) -> dict[int, str]:
    out = {}
    for n in sexpr.children(tree, "net"):
        args = [a for a in n[1:] if not isinstance(a, list)]
        name = next((str(a) for a in args if isinstance(a, Q)), None)
        if name is not None and args and not isinstance(args[0], Q) and _NUM.match(args[0]):
            out[int(float(args[0]))] = name
    return out


def net_of(node, nm) -> str:
    n = sexpr.find(node, "net")
    return (_net_name(n, nm) or "") if n is not None else ""


def uuid_of(node) -> str | None:
    for k in ("uuid", "tstamp"):
        u = sexpr.find(node, k)
        if u is not None and len(u) > 1:
            return str(u[1])
    return None


def xy(node, name: str):
    n = sexpr.find(node, name)
    if n is None:
        return None
    return float(n[1]), float(n[2])


def transform(fx: float, fy: float, fa: float, x: float, y: float) -> tuple[float, float]:
    a = math.radians(fa)
    c, s = math.cos(a), math.sin(a)
    return fx + x * c + y * s, fy - x * s + y * c


@dataclass
class Pad:
    ref: str
    number: str
    net: str
    x: float
    y: float
    angle: float
    shape: str
    w: float
    h: float
    layers: list[str] = field(default_factory=list)
    ox: float = 0.0  # (drill ... (offset ox oy)): the copper centre relative to the hole, in the pad's frame
    oy: float = 0.0

    def centre(self) -> tuple[float, float]:
        """Centre of the copper shape: the hole (x, y) unless the pad has a drill offset."""
        if self.ox == 0.0 and self.oy == 0.0:
            return self.x, self.y
        return transform(self.x, self.y, self.angle, self.ox, self.oy)

    def on_layer(self, layer: str) -> bool:
        return any(_layer_match(spec, layer) for spec in self.layers)

    def contains(self, px: float, py: float) -> bool:
        """Is the point inside the pad's main shape (custom pads: anchor only; roundrect: as rect)?"""
        a = math.radians(self.angle)
        c, s = math.cos(a), math.sin(a)
        cx0, cy0 = self.centre()
        dx, dy = px - cx0, py - cy0
        lx, ly = dx * c - dy * s, dx * s + dy * c  # inverse of transform()
        w2, h2 = self.w / 2, self.h / 2
        if self.shape == "circle":
            return lx * lx + ly * ly <= w2 * w2 + EPS
        if self.shape == "oval":
            if w2 >= h2:
                cx = max(-(w2 - h2), min(w2 - h2, lx))
                return (lx - cx) ** 2 + ly ** 2 <= h2 * h2 + EPS
            cy = max(-(h2 - w2), min(h2 - w2, ly))
            return lx ** 2 + (ly - cy) ** 2 <= w2 * w2 + EPS
        return abs(lx) <= w2 + EPS and abs(ly) <= h2 + EPS


def ref_of(fp) -> str:
    for p in sexpr.children(fp, "property"):
        if len(p) > 2 and p[1] == "Reference":
            return str(p[2])
    for t in sexpr.children(fp, "fp_text"):
        if len(t) > 2 and t[1] == "reference":
            return str(t[2])
    return "?"


def pads(tree, nm=None) -> list[Pad]:
    nm = netmap(tree) if nm is None else nm
    out = []
    for fp in sexpr.children(tree, "footprint"):
        at = sexpr.find(fp, "at")
        fx, fy = float(at[1]), float(at[2])
        fa = float(at[3]) if len(at) > 3 and not isinstance(at[3], list) and _NUM.match(at[3]) else 0.0
        ref = ref_of(fp)
        for p in sexpr.children(fp, "pad"):
            pat = sexpr.find(p, "at")
            px, py = float(pat[1]), float(pat[2])
            pa = float(pat[3]) if len(pat) > 3 and _NUM.match(str(pat[3])) else 0.0
            size = sexpr.find(p, "size")
            w, h = (float(size[1]), float(size[2])) if size is not None else (0.0, 0.0)
            lay = sexpr.find(p, "layers")
            drill = sexpr.find(p, "drill")
            off = sexpr.find(drill, "offset") if drill is not None else None
            ox, oy = (float(off[1]), float(off[2])) if off is not None and len(off) > 2 else (0.0, 0.0)
            x, y = transform(fx, fy, fa, px, py)
            out.append(Pad(ref, str(p[1]), net_of(p, nm), x, y, pa, str(p[3]) if len(p) > 3 else "?", w, h,
                           [str(a) for a in lay[1:]] if lay is not None else [], ox, oy))
    return out


def copper(tree) -> list[list]:
    return [c for c in tree[1:] if isinstance(c, list) and sexpr.head(c) in COPPER_KINDS]


def copper_points(item) -> list[tuple[float, float]]:
    h = sexpr.head(item)
    if h == "via":
        return [xy(item, "at")]
    keys = ("start", "mid", "end") if h == "arc" else ("start", "end")
    return [p for p in (xy(item, k) for k in keys) if p is not None]


def end_points(item) -> list[tuple[float, float]]:
    h = sexpr.head(item)
    if h == "via":
        return [xy(item, "at")]
    return [p for p in (xy(item, "start"), xy(item, "end")) if p is not None]


MAX_INNER = 30  # KiCad copper stack: F.Cu, In1.Cu .. In30.Cu, B.Cu


def _cu_index(name: str) -> int | None:
    if name == "F.Cu":
        return 0
    if name == "B.Cu":
        return MAX_INNER + 1
    if name.startswith("In") and name.endswith(".Cu") and name[2:-3].isdigit():
        return int(name[2:-3])
    return None


def via_span(item) -> list[str] | None:
    """Copper layers a blind/buried/micro via spans, from its (layers a b), inclusive and in stack order; None
    for a through via (layers F.Cu..B.Cu) or when the span cannot be read (then it counts as through)."""
    lay = sexpr.find(item, "layers")
    idx = [_cu_index(str(a)) for a in lay[1:]] if lay is not None else []
    if len(idx) != 2 or None in idx:
        return None
    lo, hi = sorted(idx)
    if lo == 0 and hi == MAX_INNER + 1:
        return None
    return [n for k, n in [(0, "F.Cu")] + [(i, f"In{i}.Cu") for i in range(1, MAX_INNER + 1)]
            + [(MAX_INNER + 1, "B.Cu")] if lo <= k <= hi]


def layers_of(item) -> list[str]:
    if sexpr.head(item) == "via":
        return via_span(item) or ["*.Cu"]  # through vias touch every copper layer
    lay = sexpr.find(item, "layer")
    return [str(lay[1])] if lay is not None else []


def _circle(p1, p2, p3):
    (ax, ay), (bx, by), (cx, cy) = p1, p2, p3
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-12:
        return None
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    return ux, uy, math.hypot(ax - ux, ay - uy)


def length(item) -> float:
    h = sexpr.head(item)
    if h == "segment":
        (x1, y1), (x2, y2) = xy(item, "start"), xy(item, "end")
        return math.hypot(x2 - x1, y2 - y1)
    if h == "arc":
        s, m, e = xy(item, "start"), xy(item, "mid"), xy(item, "end")
        circ = _circle(s, m, e)
        if circ is None:
            return math.dist(s, m) + math.dist(m, e)
        ux, uy, r = circ
        a1 = math.atan2(s[1] - uy, s[0] - ux)
        a2 = math.atan2(m[1] - uy, m[0] - ux)
        a3 = math.atan2(e[1] - uy, e[0] - ux)
        sweep1 = (a2 - a1) % (2 * math.pi)
        sweep2 = (a3 - a2) % (2 * math.pi)
        if sweep1 + sweep2 > 2 * math.pi:  # mid is reached going the other way round
            sweep1, sweep2 = 2 * math.pi - sweep1, 2 * math.pi - sweep2
        return r * (sweep1 + sweep2)
    return 0.0


def _graphic_points(g) -> list[tuple[float, float]]:
    """Points whose bounding box covers the graphic (arcs: their full circle)."""
    h = sexpr.head(g) or ""
    pts = [p for p in (xy(g, k) for k in ("start", "mid", "end", "center")) if p is not None]
    p = sexpr.find(g, "pts")
    if p is not None:
        pts += [(float(q[1]), float(q[2])) for q in sexpr.children(p, "xy")]
    if h.endswith("_circle") and xy(g, "center") and xy(g, "end"):
        (cx, cy), (ex, ey) = xy(g, "center"), xy(g, "end")
        r = math.hypot(ex - cx, ey - cy)
        pts += [(cx - r, cy - r), (cx + r, cy + r)]
    if h.endswith("_arc") and all(xy(g, k) for k in ("start", "mid", "end")):
        circ = _circle(xy(g, "start"), xy(g, "mid"), xy(g, "end"))
        if circ is not None:
            cx, cy, r = circ
            pts += [(cx - r, cy - r), (cx + r, cy + r)]
    return pts


def outline_box(tree):
    """(xmin, ymin, xmax, ymax) of every Edge.Cuts graphic, board-level and inside footprints; None if none."""
    pts: list[tuple[float, float]] = []
    for c in tree[1:]:
        if isinstance(c, list) and (sexpr.head(c) or "").startswith("gr_"):
            lay = sexpr.find(c, "layer")
            if lay is not None and lay[1] == "Edge.Cuts":
                pts += _graphic_points(c)
    for fp in sexpr.children(tree, "footprint"):
        at = sexpr.find(fp, "at")
        fx, fy = float(at[1]), float(at[2])
        fa = float(at[3]) if len(at) > 3 and _NUM.match(str(at[3])) else 0.0
        for c in fp[1:]:
            if isinstance(c, list) and (sexpr.head(c) or "").startswith("fp_"):
                lay = sexpr.find(c, "layer")
                if lay is not None and lay[1] == "Edge.Cuts":
                    pts += [transform(fx, fy, fa, x, y) for x, y in _graphic_points(c)]
    if not pts:
        return None
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def strip_copper(tree, fills: bool = True) -> None:
    """Remove all tracks, arcs and vias (and zone fills) in place: the unrouted board."""
    tree[:] = [c for c in tree if sexpr.head(c) not in COPPER_KINDS]
    if fills:
        for z in sexpr.children(tree, "zone"):
            z[:] = [c for c in z if sexpr.head(c) not in FILL_KINDS]
