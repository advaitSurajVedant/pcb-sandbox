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

    def violations(self, poly, layer, net, exempt=()):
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
                if any(rect[0] - 1e-3 <= e[0] <= rect[2] + 1e-3 and rect[1] - 1e-3 <= e[1] <= rect[3] + 1e-3 for e in exempt):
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


import os
E133 = os.environ.get("PCB_E133", "0") == "1"  # E133 (diagnose): bus pads start from the designer's own escape (PCB_E133_DES)
PADVIA = os.environ.get("PCB_E133", "0") == "1" or (os.environ.get("PCB_E103_PADVIA", "") == "1" and os.environ.get("PCB_E100_ORACLE_LAYER", "") == "1") or os.environ.get("PCB_E130", "0") == "1" or os.environ.get("PCB_E131", "0") == "1"


STAGGER = PADVIA and (os.environ.get("PCB_E104_STAGGER", "") == "1" or os.environ.get("PCB_E130", "0") == "1" or os.environ.get("PCB_E131", "0") == "1")


def _pad_via(ck, ix, d, net, P, ply, toward, why, far=False):
    """E103: a through via beside pad P (a pad on layer ply only): the legal spot nearest P, leaning toward `toward`,
    with a straight stub P->via on ply. Returns the via point or None (why counts the refusals by rule)."""
    from router.bundle_core import stubs
    via = d["via"]
    base = math.atan2(toward[1] - P[1], toward[0] - P[0])
    cands = []
    vp = via[0] + ck.c  # E104: a far pad's via starts about 2x via pitch out (staggered with its near neighbours)
    r0 = 2.0 * vp if (STAGGER and far) else 0.25
    for k in range(34):
        r = r0 + 0.1 * k
        if STAGGER and r > 6.0:
            break
        for a in range(24):
            ang = a * math.pi / 12
            lean = abs((ang - base + math.pi) % (2 * math.pi) - math.pi)
            cands.append((r + 0.25 * lean, (P[0] + r * math.cos(ang), P[1] + r * math.sin(ang))))
    cands.sort(key=lambda x: x[0])
    n_via = n_stub = 0
    for _, q in cands:
        if not stubs._via_ok(ck, ix, q, net, via):
            n_via += 1
            continue
        if ck.violations([P, q], ply, net, exempt=(P,)):
            n_stub += 1
            continue
        return q
    k = "no_spot:stub_blocked" if n_stub > 0 else "no_spot:via_clearance"
    why[k] = why.get(k, 0) + 1
    return None


E131 = os.environ.get("PCB_E131", "0") == "1"  # E131: the via sits IN the pad (E121 spots), placed before its ribbon


def _pad_via_in(ck, ix, d, net, P, why):
    """E131: an in-pad through via at pad P (E121's candidates and checks). Returns the via point or None."""
    from router.bundle_core import vip
    via = d["via"]
    for kind, V in vip._cands(ck, ix, P, net, via[0]):
        r = vip._via_ok_in_pad(ck, ix, V, net, via, (P,))
        if r:
            why["inpad:" + r] = why.get("inpad:" + r, 0) + 1
            continue
        if any(math.dist(V, v[0]) < via[0] + ck.c for v in ck.vias):
            why["inpad:via"] = why.get("inpad:via", 0) + 1
            continue
        return V
    why["no_spot:inpad"] = why.get("no_spot:inpad", 0) + 1
    return None


def _mark(ck, d, padvias):
    return (len(ck.pads), len(d["padvia_rects"]), len(ck.vias), len(padvias), {ly: len(v) for ly, v in ck.kept.items()})


def _undo(ck, d, padvias, m):
    del ck.pads[m[0]:]
    del d["padvia_rects"][m[1]:]
    del ck.vias[m[2]:]
    del padvias[m[3]:]
    for ly, v in ck.kept.items():
        if hasattr(v, "truncate"):
            v.truncate(m[4].get(ly, 0))
        else:
            del v[m[4].get(ly, 0):]


E135 = os.environ.get("PCB_E135", "0") == "1"  # E135: ribbon centre line slid beside the pad row to a clear offset
E130 = os.environ.get("PCB_E130", "0") == "1" or os.environ.get("PCB_E131", "0") == "1"  # E130: a ribbon that fails on its layer is tried on the other copper layer


E448 = os.environ.get("PCB_E448", "") == "1"  # E448: at a pooled side each trunk bends through its own pin gap


def _e448_bend(poly, m, T, h):
    """poly with the stretch around its nearest point to m replaced by P_in, T, P_out (T = this trunk's gap mid)."""
    best = None
    for i in range(len(poly) - 1):
        a, b = poly[i], poly[i + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        if L2 < 1e-12:
            continue
        t = max(0.0, min(1.0, ((m[0] - a[0]) * dx + (m[1] - a[1]) * dy) / L2))
        q = (a[0] + t * dx, a[1] + t * dy)
        dd = math.dist(q, m)
        if best is None or dd < best[0]:
            best = (dd, i, q, (dx, dy))
    if best is None:
        return None, None
    _, i, q, (dx, dy) = best
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    pin, pout = (T[0] - ux * h, T[1] - uy * h), (T[0] + ux * h, T[1] + uy * h)
    # keep poly points before q - h and after q + h (arc length along the polyline)
    def arc_to(j, pt):
        return sum(math.dist(poly[k], poly[k + 1]) for k in range(j)) + math.dist(poly[j], pt)
    sq = arc_to(i, q)
    pre, post = [], []
    acc = 0.0
    for k, pt in enumerate(poly):
        if k > 0:
            acc += math.dist(poly[k - 1], pt)
        if acc < sq - 1.5 * h:
            pre.append(pt)
        elif acc > sq + 1.5 * h:
            post.append(pt)
    if not pre or not post:
        return None, None
    return pre + [pin, T, pout] + post, (pin, T, pout)


E453 = os.environ.get("PCB_E453", "") == "1"  # E453: the gap bend snaps to the real pad gap, runs straight past the pin row, jogs after it
E453_LEAD0 = os.environ.get("PCB_E453_LEAD0", "1") == "1"  # lead may start at the ribbon end
E453_WHY = {}
E453_BEST = os.environ.get("PCB_E453_BEST", "0") == "1"  # per spot: first of variants 2, 1, 0 that passes the check
E453_MARGIN = 0.3  # mm of lead beyond the pin row's keepout before the jog


def _e453_bend(poly, m, T, h, ck, layer, net=None, variant=None):
    """Like _e448_bend, but T is slid across the row to the nearest real gap between pads, and the lead runs straight (along
    the ribbon direction) until past the pin row's keepout; the sideways jog is made beyond it. Returns (poly, segs) where segs are
    the segments to check: jog-in, lead, jog-out."""
    if variant is None:   # 2 = lead may start at the ribbon end and drop vertices inside the lead; 1 = start/end only; 0 = neither
        variant = 2 if E453_LEAD0 else 0
    best = None
    for i in range(len(poly) - 1):
        a, b = poly[i], poly[i + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        if L2 < 1e-12:
            continue
        t = max(0.0, min(1.0, ((m[0] - a[0]) * dx + (m[1] - a[1]) * dy) / L2))
        q = (a[0] + t * dx, a[1] + t * dy)
        dd = math.dist(q, m)
        if best is None or dd < best[0]:
            best = (dd, i, q, (dx, dy))
    if best is None:
        return None, None
    _, i, q, (dx, dy) = best
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    r = ck.w / 2 + getattr(ck, 'cp', ck.c)
    pn = getattr(ck, 'padnet', None)
    lt = lambda P: P[0] * nx + P[1] * ny   # lateral coordinate (across the row)
    ls = lambda P: P[0] * ux + P[1] * uy   # longitudinal (along the ribbon)
    # pads of the row: near T longitudinally (within 2 cells of h) and within 3 pitches laterally
    near = []
    for pi_, (rect, ly) in enumerate(ck.pads):
        if ly and layer not in ly:
            continue
        if pn and net is not None and pi_ < len(pn) and pn[pi_] == net:
            continue
        cs = [(rect[0], rect[1]), (rect[2], rect[1]), (rect[2], rect[3]), (rect[0], rect[3])]
        lat = [lt(c) for c in cs]
        lon = [ls(c) for c in cs]
        if min(lon) - 2 * h < ls(T) < max(lon) + 2 * h and min(lat) - 3 * h < lt(T) < max(lat) + 3 * h:
            near.append((min(lat) - r, max(lat) + r, min(lon) - r, max(lon) + r))
    # free lateral gaps between inflated pad intervals
    ivs = sorted((a_, b_) for a_, b_, _, _ in near)
    merged = []
    for a_, b_ in ivs:
        if merged and a_ <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b_)
        else:
            merged.append([a_, b_])
    t0 = lt(T)
    for a_, b_ in merged:
        if a_ < t0 < b_:   # T sits inside a pad's keepout: slide to the nearer side of this block if it is free
            lo, hi = a_ - 1e-3, b_ + 1e-3
            t0 = lo if abs(t0 - lo) < abs(t0 - hi) else hi
            break
    if near:
        s0 = min(c for _, _, c, _ in near) - E453_MARGIN
        s1 = max(d for _, _, _, d in near) + E453_MARGIN
    else:
        s0, s1 = ls(T) - h, ls(T) + h
    s0, s1 = min(s0, ls(T) - h), max(s1, ls(T) + h)
    dt = t0 - lt(T)
    T2 = (T[0] + nx * dt, T[1] + ny * dt)
    sT = ls(T)
    pin = (T2[0] + ux * (s0 - sT), T2[1] + uy * (s0 - sT))
    pout = (T2[0] + ux * (s1 - sT), T2[1] + uy * (s1 - sT))
    sqs = ls(q)
    qlat = lt(q)
    jog = max(0.5 * h, abs(t0 - qlat))   # jog at most 45 degrees
    rects = [rc for pi_, (rc, ly) in enumerate(ck.pads)
             if (not ly or layer in ly) and not (pn and net is not None and pi_ < len(pn) and pn[pi_] == net)]

    def at(sv, lat):
        return (ux * sv + nx * lat, uy * sv + ny * lat)

    def jog_ok(sa, sb):   # jog from (sa, qlat) to (sb, t0)
        pa, pb = at(sa, qlat), at(sb, t0)
        return all(seg_rect(pa, pb, rc) >= r for rc in rects)

    sin = s0
    for _ in range(40):
        if jog_ok(sin - jog, sin):
            break
        sin -= 0.2
    sout = s1
    for _ in range(40):
        if jog_ok(sout + jog, sout):
            break
        sout += 0.2
    pin, pout = at(sin, t0), at(sout, t0)
    cin, cout = at(sin - jog, qlat), at(sout + jog, qlat)
    pre = [pt for k, pt in enumerate(poly) if k <= i and ls(pt) < ls(cin) - 1e-6]
    post = [pt for k, pt in enumerate(poly) if k > i and ls(pt) > ls(cout) + 1e-6]
    if variant >= 1:   # the lead may start at the ribbon's own end (cin/cout on the straight extension of the end segment)
        if not pre and i == 0:
            pre = [cin]
            E453_WHY["lead_from_start"] = E453_WHY.get("lead_from_start", 0) + 1
        if not post and i == len(poly) - 2:
            post = [cout]
            E453_WHY["lead_to_end"] = E453_WHY.get("lead_to_end", 0) + 1
    if variant >= 2:   # mid-ribbon: vertices of segment i that lie inside the lead are dropped; the lead joins the vertex before them
        if not pre and i > 0:
            pre = list(poly[:i])
            E453_WHY["pre_drop_inside"] = E453_WHY.get("pre_drop_inside", 0) + 1
        if not post and i < len(poly) - 2:
            post = list(poly[i + 2:])
            E453_WHY["post_drop_inside"] = E453_WHY.get("post_drop_inside", 0) + 1
    if not pre or not post:
        k = ("no_pre_end_seg" if i == 0 else "no_pre_mid") if not pre else ("no_post_end_seg" if i == len(poly) - 2 else "no_post_mid")
        E453_WHY[k] = E453_WHY.get(k, 0) + 1
        return None, None
    return pre + [cin, pin, pout, cout] + post, (cin, pin, pout, cout)


E448_LEAD = float(os.environ.get("PCB_E448_LEAD", "1"))  # lead-in/out length of the gap bend, in grid cells


def _e448_why(ck, tri, layer, net):
    """which check fails for a bend: counts per kind over its two segments (pin->T = lead-in, T->pout = lead-out)."""
    out = {}
    r = ck.w / 2 + ck.c
    x0, y0, x1, y1 = ck.bbox
    for nm, (a, b) in (("in", (tri[0], tri[1])), ("out", (tri[1], tri[2]))):
        for rect, ly in ck.pads:
            if (not ly or layer in ly) and seg_rect(a, b, rect) < r:
                out[nm + ":pad"] = out.get(nm + ":pad", 0) + 1
        for c, e, onet in ck.kept.get(layer, ()):
            need = ck.w + ck.c if onet != net else ck.w
            if seg_seg(a, b, c, e) < need - 1e-6:
                out[nm + ":trunk"] = out.get(nm + ":trunk", 0) + 1
        for q in (a, b):
            if not (x0 + ck.gap <= q[0] <= x1 - ck.gap and y0 + ck.gap <= q[1] <= y1 - ck.gap):
                out[nm + ":bounds"] = out.get(nm + ":bounds", 0) + 1
        for e in ck.edges:
            if seg_seg(a, b, (e[0], e[1]), (e[2], e[3])) < ck.gap:
                out[nm + ":edge"] = out.get(nm + ":edge", 0) + 1
    return out or {"other": 1}


def draw_lanes(d, gs, grid, placed, by_id, side_mid, trim=1, stubs=True):
    """placed: corridors.place_corridors()['placed']. Returns (lanes, stats). `trim`: points dropped at each end
    of the corridor so the last stretch (pad fan-out) is left to Freerouting."""
    d["padvia_rects"] = []
    ck = Checker(d)
    ck.dref = d
    pitch = ck.w + ck.c
    lanes = []
    padvias, pv_why, pv_ix = [], {}, None
    if PADVIA and d.get("via"):
        from router.bundle_core import stubs as _st
        ck.vias = []
        ck.pads = list(ck.pads)
        pv_ix = _st.Index(ck)
    st = {"groups": len(placed), "drawn": 0, "dropped_bounds": 0, "dropped_clear": 0, "short": 0}
    pre131 = {}
    pre133, c133 = {}, {"given": 0, "none": 0, "via": 0}
    if E133 and pv_ix is not None:
        import sys
        sys.path.insert(0, "scripts")
        import e133_stubs as _e133
        des = os.environ["PCB_E133_DES"]
        allp = [q for p in placed for cid in gs[p["group"]]["conns"] for q in (by_id[cid]["a"], by_id[cid]["b"])]
        for p in placed:
            for cid in gs[p["group"]]["conns"]:
                for i, P in enumerate((by_id[cid]["a"], by_id[cid]["b"])):
                    o = min((q for q in allp if math.dist(q, P) > 1e-6), key=lambda q: math.dist(q, P), default=None)
                    if o is None:
                        continue
                    n_ = math.dist(o, P)
                    e = _e133.escape(des, by_id[cid]["net"], P, ((o[0] - P[0]) / n_, (o[1] - P[1]) / n_))
                    if e is None:
                        c133["none"] += 1
                        continue
                    c133["given"] += 1
                    if e["via"] is not None:
                        c133["via"] += 1
                        h_ = d["via"][0] / 2
                        q = e["via"]
                        rect = ((q[0] - h_, q[1] - h_, q[0] + h_, q[1] + h_), ())
                        ck.pads.append(rect)
                        ck.vias.append((q, by_id[cid]["net"]))
                        e["rect"] = rect
                    if len(e["poly"]) > 1:
                        ck.keep_lane(e["poly"], e["layer"], by_id[cid]["net"])
                    e["end"] = e["via"] if e["via"] is not None else e["poly"][-1]
                    pre133[(cid, i)] = e
        st["e133"] = c133
    if E131 and pv_ix is not None:  # E131: every F.Cu-only bus pad's in-pad via first, obstacle for every ribbon
        h_ = d["via"][0] / 2
        for p in placed:
            for cid in gs[p["group"]]["conns"]:
                for i, P in enumerate((by_id[cid]["a"], by_id[cid]["b"])):
                    if (cid, i) in pre133 or _pad_on_layer(ck, P, "B.Cu") or not _pad_on_layer(ck, P, "F.Cu"):
                        continue
                    q = _pad_via_in(ck, pv_ix, d, by_id[cid]["net"], P, pv_why)
                    if q is None:
                        continue
                    rect = ((q[0] - h_, q[1] - h_, q[0] + h_, q[1] + h_), ())
                    ck.pads.append(rect)
                    ck.vias.append((q, by_id[cid]["net"]))
                    pre131[(cid, i)] = (q, rect)
        st["e131_pre"] = len(pre131)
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
            if E448 and p.get("assign"):
                g448 = st.setdefault("e448", {}).setdefault(p["group"], {"n": n, "need": 0, "bent": 0, "drawn": 0})
                for sk, al in p["assign"].items():
                    slots = []
                    for gk, cnt_ in sorted(al, key=lambda x: (side_mid(grid, x[0])[0] * -uy + side_mid(grid, x[0])[1] * ux)):
                        slots += [(gk, j_, cnt_) for j_ in range(cnt_)]
                    if len(slots) != n:
                        continue
                    gk, j_, cnt_ = slots[k]
                    g448["need"] += 1
                    mid = side_mid(grid, sk)
                    T = side_mid(grid, gk)
                    best_ = min(range(len(poly) - 1), key=lambda i_: math.dist(poly[i_], mid))
                    dx_, dy_ = poly[best_ + 1][0] - poly[best_][0], poly[best_ + 1][1] - poly[best_][1]
                    L_ = math.hypot(dx_, dy_) or 1
                    sh = (j_ - (cnt_ - 1) / 2) * pitch
                    T = (T[0] - dy_ / L_ * sh, T[1] + dx_ / L_ * sh)
                    if E453 and E453_BEST:
                        for var_ in (2, 1, 0):
                            np_, tri = _e453_bend(poly, mid, T, grid.cell * E448_LEAD, ck, p["layer"], net, var_)
                            if np_ is not None and len(np_) >= 2 and not ck.violations(list(tri), p["layer"], net):
                                E453_WHY["best_v%d" % var_] = E453_WHY.get("best_v%d" % var_, 0) + 1
                                break
                    elif E453:
                        np_, tri = _e453_bend(poly, mid, T, grid.cell * E448_LEAD, ck, p["layer"], net)
                    else:
                        np_, tri = _e448_bend(poly, mid, T, grid.cell * E448_LEAD)
                    if np_ is None:
                        st.setdefault("e448_why", {})["nobend"] = st.get("e448_why", {}).get("nobend", 0) + 1
                        continue
                    if ck.violations(list(tri), p["layer"], net) or len(np_) < 2:
                        for k_, v_ in _e448_why(ck, tri, p["layer"], net).items():
                            w_ = st.setdefault("e448_why", {})
                            w_[k_] = w_.get(k_, 0) + v_
                        continue
                    poly = np_
                    g448["bent"] += 1
            ex = ()
            layer = p["layer"]
            alts = [layer] + ([("B.Cu" if layer == "F.Cu" else "F.Cu")] if E130 else [])
            done_ = False
            for layer in alts:
                if done_:
                    break
                if stubs:
                    a_, b_ = by_id[cid]["a"], by_id[cid]["b"]
                    mk = _mark(ck, d, padvias) if pv_ix is not None else None
                    if pv_ix is not None:  # E103: a pad off the lane's layer gets a via beside it, lane runs via to via
                        alt = "B.Cu" if layer == "F.Cu" else "F.Cu"
                        ends = [a_, b_]
                        far = bool(STAGGER and (st["drawn"] % 2))
                        for i, (P, T) in enumerate(((a_, poly[0]), (b_, poly[-1]))):
                            if E133 and (cid, i) in pre133:
                                e = pre133[(cid, i)]
                                if e["via"] is None and e["layer"] != layer:
                                    ends = None
                                    st["e133_layer_mismatch"] = st.get("e133_layer_mismatch", 0) + 1
                                    break
                                if e["via"] is not None:
                                    padvias.append({"via": e["via"], "pad": P, "net": net, "conn": cid, "layer": alt, "e133": e})
                                else:
                                    padvias.append({"pad": P, "net": net, "conn": cid, "e133": e})
                                ends[i] = e["end"]
                                continue
                            if E131:
                                if layer == "F.Cu":
                                    continue
                                if (cid, i) not in pre131:
                                    if _pad_on_layer(ck, P, "B.Cu"):
                                        continue
                                    ends = None
                                    break
                                q, rect = pre131[(cid, i)]
                                padvias.append({"via": q, "pad": P, "net": net, "conn": cid, "layer": alt})
                                ends[i] = q
                                continue
                            if _pad_on_layer(ck, P, layer) or not _pad_on_layer(ck, P, alt):
                                continue
                            if E131:
                                q = _pad_via_in(ck, pv_ix, d, net, P, pv_why)
                            else:
                                q = _pad_via(ck, pv_ix, d, net, P, alt, T, pv_why, far)
                            if q is None and STAGGER and not E131:
                                q = _pad_via(ck, pv_ix, d, net, P, alt, T, pv_why, not far)
                            if q is None:
                                ends = None
                                break
                            h = d["via"][0] / 2
                            rect = ((q[0] - h, q[1] - h, q[0] + h, q[1] + h), ())
                            ck.pads.append(rect)
                            d["padvia_rects"].append(rect)
                            ck.vias.append((q, net))
                            if not E131:
                                ck.keep_lane([P, q], alt, net)
                            padvias.append({"via": q, "pad": P, "net": net, "conn": cid, "layer": alt})
                            ends[i] = q
                        if ends is None:
                            _undo(ck, d, padvias, mk)
                            if STAGGER and _pad_on_layer(ck, a_, alt) and _pad_on_layer(ck, b_, alt):
                                layer = alt  # E104: no via fits: keep the lane on the pads' own layer
                                st["padvia_kept_on_pad_layer"] = st.get("padvia_kept_on_pad_layer", 0) + 1
                                ends = [a_, b_]
                            else:
                                st["dropped_padvia"] = st.get("dropped_padvia", 0) + 1
                                continue
                        a_, b_ = ends
                    elif not (_pad_on_layer(ck, a_, layer) and _pad_on_layer(ck, b_, layer)):
                        alt = "B.Cu" if layer == "F.Cu" else "F.Cu"
                        if _pad_on_layer(ck, a_, alt) and _pad_on_layer(ck, b_, alt):
                            layer = alt
                            st["layer_swapped"] = st.get("layer_swapped", 0) + 1
                    full = _pad_to_pad(ck, poly, layer, net, a_, b_, free=E133)
                    if E135:  # E135: slide the ribbon across the pad row, one pitch at a time, to the nearest clear offset
                        x0_, y0_, x1_, y1_ = ck.bbox
                        cap = max(1, int(min(x1_ - x0_, y1_ - y0_) / pitch / 4))
                        cands = [0] + [s_ * j for j in range(1, cap + 1) for s_ in (1, -1)]
                        okp = None
                        for sh in cands:
                            ps = poly if sh == 0 else merge_collinear(offset_poly(pts, o + sh * pitch))
                            if len(ps) < 2:
                                continue
                            fs = full if sh == 0 else _pad_to_pad(ck, ps, layer, net, a_, b_, free=E133)
                            if fs is None:
                                continue
                            if not ck.violations(fs, layer, net, exempt=(fs[0], fs[-1])):
                                okp = (sh, fs)
                                break
                        if okp is not None:
                            full = okp[1]
                            if okp[0]:
                                st["e135_shifted"] = st.get("e135_shifted", 0) + 1
                    if full is None:
                        if mk is not None:
                            _undo(ck, d, padvias, mk)
                        st["dropped_stub"] = st.get("dropped_stub", 0) + 1
                        continue
                    poly = full
                    ex = (poly[0], poly[-1])
                v = ck.violations(poly, layer, net, exempt=ex)
                if v:
                    if os.environ.get("PCB_E129_DUMP"):
                        from router.bundle_core import e129_dump
                        e129_dump.dump("ribbon", cid, ck, poly, layer, net, ex)
                    if pv_ix is not None:
                        _undo(ck, d, padvias, mk)
                    st["dropped_clear"] += 1
                    continue
                ck.keep_lane(poly, layer, net)
                lanes.append({"net": net, "layer": layer, "poly": poly, "width": d.get("netcls", {}).get(net, (d["width"],))[0], "conn": cid})
                for pv in padvias:
                    if pv["conn"] == cid and not pv.get("done"):
                        pv["done"] = True
                        if pv.get("e133") and len(pv["e133"]["poly"]) > 1:
                            lanes.append({"net": net, "layer": pv["e133"]["layer"], "poly": pv["e133"]["poly"], "conn": cid,
                                          "width": d.get("netcls", {}).get(net, (d["width"],))[0], "src": "padstub"})
                        if not E131:
                            lanes.append({"net": net, "layer": pv["layer"], "poly": [pv["pad"], pv["via"]], "conn": cid,
                                          "width": d.get("netcls", {}).get(net, (d["width"],))[0], "src": "padvia"})
                st["drawn"] += 1
                if E448 and st.get("e448", {}).get(p["group"]):
                    st["e448"][p["group"]]["drawn"] += 1
                    lanes[-1]["gap"] = True
                done_ = True
            if done_ and E130 and layer != p["layer"]:
                st["e130_other_layer"] = st.get("e130_other_layer", 0) + 1
    # independent recount: every kept lane against every other kept lane and static obstacles
    st["overlaps"] = recount(d, lanes)
    if E131:
        used = {tuple(pv["via"]) for pv in padvias if pv.get("via")}
        d["padvia_rects"] = [r_ for (q_, r_) in pre131.values() if tuple(q_) in used]
        d["padvia_rects"] += [e_["rect"] for e_ in pre133.values() if e_.get("rect") and tuple(e_["via"]) in used]
        padvias[:] = [pv for pv in padvias if pv.get("via")]
        st["e131_used"] = len(used)
    st["padvias"] = padvias
    st["padvia_refused"] = pv_why
    return lanes, st


def _pad_on_layer(ck, pt, layer):
    hit = [ly for rect, ly in ck.pads if rect[0] - 1e-3 <= pt[0] <= rect[2] + 1e-3 and rect[1] - 1e-3 <= pt[1] <= rect[3] + 1e-3]
    return bool(hit) and any((not ly) or layer in ly for ly in hit)


def _stub_options(P, Q):
    dx, dy = Q[0] - P[0], Q[1] - P[1]
    opts = [[P, Q]]
    m = min(abs(dx), abs(dy))
    if m > 1e-6:
        sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
        opts.append([P, (P[0] + sx * m, P[1] + sy * m), Q])
        opts.append([P, (Q[0] - sx * m, Q[1] - sy * m), Q])
    return opts


def _pad_to_pad(ck, poly, layer, net, a, b, free=False):
    """extend the lane at both ends to its connection's pads; None unless a legal full path exists."""
    if not free and not (_pad_on_layer(ck, a, layer) and _pad_on_layer(ck, b, layer)):
        return None

    def dist(p, q):
        return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
    if dist(a, poly[0]) + dist(b, poly[-1]) > dist(b, poly[0]) + dist(a, poly[-1]):
        a, b = b, a
    ex = (a, b)
    h = t = None
    for o in _stub_options(a, poly[0]):
        if ck.violations(o, layer, net, exempt=ex) == 0:
            h = o
            break
    if h is None:
        return None
    for o in _stub_options(poly[-1], b):
        if ck.violations(o, layer, net, exempt=ex) == 0:
            t = o
            break
    if t is None:
        return None
    return merge_collinear(h[:-1] + list(poly) + t[1:])


def recount(d, lanes):
    """violations among the final set (must be 0): static obstacles plus lane-to-lane of different nets."""
    ck = Checker(d)
    n = 0
    for ln in lanes:
        n += ck.violations(ln["poly"], ln["layer"], ln["net"], exempt=(ln["poly"][0], ln["poly"][-1]))
        ck.keep_lane(ln["poly"], ln["layer"], ln["net"])
    return n
