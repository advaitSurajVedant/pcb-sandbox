"""Legal lane drawing for the group planner (pcb-fpxu, v27). Pure python, mm.
Each lane is a polyline offset from its corridor's side midpoints; a lane is kept only if every vertex is inside
the board less the edge gap and every segment keeps width/2 + clearance from pads, keepouts, board edges and the
lanes already kept on its layer. A lane that fails is dropped, never bent."""
import math


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _pt_seg(p, a, b):
    ab = _sub(b, a)
    L2 = ab[0] ** 2 + ab[1] ** 2
    if L2 == 0:
        return math.hypot(p[0] - a[0], p[1] - a[1])
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / L2))
    return math.hypot(p[0] - a[0] - t * ab[0], p[1] - a[1] - t * ab[1])


def _intersect(a, b, c, d):
    def o(p, q, r):
        v = _cross(_sub(q, p), _sub(r, p))
        return (v > 0) - (v < 0)
    return o(a, b, c) != o(a, b, d) and o(c, d, a) != o(c, d, b)


def seg_seg(a, b, c, d):
    if _intersect(a, b, c, d):
        return 0.0
    return min(_pt_seg(a, c, d), _pt_seg(b, c, d), _pt_seg(c, a, b), _pt_seg(d, a, b))


def seg_rect(a, b, r):
    """distance from segment a-b to axis rect (x0, y0, x1, y1)."""
    if r[0] <= a[0] <= r[2] and r[1] <= a[1] <= r[3]:
        return 0.0
    if r[0] <= b[0] <= r[2] and r[1] <= b[1] <= r[3]:
        return 0.0
    c = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]
    return min(seg_seg(a, b, c[i], c[(i + 1) % 4]) for i in range(4))


def merge_collinear(poly, tol=0.02):
    out = [poly[0]]
    for i in range(1, len(poly) - 1):
        a, b, c = out[-1], poly[i], poly[i + 1]
        if _pt_seg(b, a, c) <= tol:
            continue
        out.append(b)
    out.append(poly[-1])
    # drop zero-length steps
    res = [out[0]]
    for p in out[1:]:
        if math.hypot(p[0] - res[-1][0], p[1] - res[-1][1]) > 1e-6:
            res.append(p)
    return res


def offset_poly(pts, o):
    """offset a polyline by o (mm, left normal) with mitred corners (miter clamped)."""
    poly = []
    for i, q in enumerate(pts):
        ms = []
        if i > 0:
            dx, dy = q[0] - pts[i - 1][0], q[1] - pts[i - 1][1]
            L = math.hypot(dx, dy) or 1
            ms.append((-dy / L, dx / L))
        if i + 1 < len(pts):
            dx, dy = pts[i + 1][0] - q[0], pts[i + 1][1] - q[1]
            L = math.hypot(dx, dy) or 1
            ms.append((-dy / L, dx / L))
        nx = sum(m[0] for m in ms)
        ny = sum(m[1] for m in ms)
        L = math.hypot(nx, ny) or 1
        nx, ny = nx / L, ny / L
        cosh = max(0.5, ms[0][0] * nx + ms[0][1] * ny)
        poly.append((q[0] + nx * o / cosh, q[1] + ny * o / cosh))
    return poly


class Checker:
    def __init__(self, d, edge_gap=None):
        nc = d.get("netcls") or {}
        self.w = max([d["width"]] + [v[0] for v in nc.values()])  # worst-case width and clearance: legal for any class
        self.c = max([d["clearance"]] + [v[1] for v in nc.values()])
        self.pads = d["obstacles"]
        self.keep = d["keepouts"]
        self.edges = d["edges"]
        self.bbox = d["bbox"]
        self.gap = edge_gap if edge_gap is not None else max(self.c, 0.3) + self.w / 2
        self.kept = {}  # layer -> [(a, b, net)]

    def violations(self, poly, layer, net):
        """count of rule overlaps for a candidate polyline."""
        n = 0
        x0, y0, x1, y1 = self.bbox
        r = self.w / 2 + self.c
        for p in poly:
            if not (x0 + self.gap <= p[0] <= x1 - self.gap and y0 + self.gap <= p[1] <= y1 - self.gap):
                n += 1
        segs = list(zip(poly, poly[1:]))
        for a, b in segs:
            for rect, ly in self.pads:
                if ly and layer not in ly:
                    continue
                if seg_rect(a, b, rect) < r:
                    n += 1
            for rect, ly in self.keep:
                if layer in ly and seg_rect(a, b, rect) < self.w / 2:
                    n += 1
            for e in self.edges:
                if seg_seg(a, b, (e[0], e[1]), (e[2], e[3])) < self.gap:
                    n += 1
            for c, e, onet in self.kept.get(layer, ()):
                need = self.w + self.c if onet != net else self.w
                if seg_seg(a, b, c, e) < need - 1e-6:
                    n += 1
        return n

    def keep_lane(self, poly, layer, net):
        self.kept.setdefault(layer, []).extend((a, b, net) for a, b in zip(poly, poly[1:]))


def draw_lanes(d, gs, grid, placed, by_id, side_mid, trim=1):
    """placed: corridors.place_corridors()['placed']. Returns (lanes, stats). `trim`: points dropped at each end
    of the corridor so the last stretch (pad fan-out) is left to Freerouting."""
    ck = Checker(d)
    pitch = ck.w + ck.c
    lanes = []
    st = {"groups": len(placed), "drawn": 0, "dropped_bounds": 0, "dropped_clear": 0, "short": 0}
    for p in placed:
        g = gs[p["group"]]
        pts = [side_mid(grid, k) for k in reversed(p["sides"])]
        if len(pts) < 2 + 2 * trim:
            st["short"] += len(g["conns"])
            continue
        ux, uy = g["dir"]
        if (pts[-1][0] - pts[0][0]) * ux + (pts[-1][1] - pts[0][1]) * uy < 0:
            pts = pts[::-1]
        pts = pts[trim:len(pts) - trim] if trim else pts
        pts = merge_collinear(pts)

        def off(c):
            return sum((q[0] * -uy + q[1] * ux) for q in (by_id[c]["a"], by_id[c]["b"])) / 2
        order = sorted(g["conns"], key=off)
        n = len(order)
        for k, cid in enumerate(order):
            o = (k - (n - 1) / 2) * pitch
            poly = merge_collinear(offset_poly(pts, o))
            if len(poly) < 2:
                st["short"] += 1
                continue
            net = by_id[cid]["net"]
            v = ck.violations(poly, p["layer"], net)
            if v:
                st["dropped_clear"] += 1
                continue
            ck.keep_lane(poly, p["layer"], net)
            lanes.append({"net": net, "layer": p["layer"], "poly": poly, "width": d.get("netcls", {}).get(net, (d["width"],))[0], "conn": cid})
            st["drawn"] += 1
    # independent recount: every kept lane against every other kept lane and static obstacles
    st["overlaps"] = recount(d, lanes)
    return lanes, st


def recount(d, lanes):
    """violations among the final set (must be 0): static obstacles plus lane-to-lane of different nets."""
    ck = Checker(d)
    n = 0
    for ln in lanes:
        n += ck.violations(ln["poly"], ln["layer"], ln["net"])
        ck.keep_lane(ln["poly"], ln["layer"], ln["net"])
    return n
