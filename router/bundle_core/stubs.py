"""Pad-to-lane stubs by A* on a fine lattice (8 directions) instead of fr_keepout's straight/one-bend options.
stub(ck, layer, net, P, Q, exempt) -> polyline P..Q or None. Legal by Checker.violations (final check)."""
import heapq
import math

from .model import exempt_hit
from router.fr_keepout.lanes import seg_rect, seg_seg, merge_collinear

SQ2 = math.sqrt(2)


class Index:
    """Spatial hash of a Checker's pads for fast point tests."""

    def __init__(self, ck, cell=2.0):
        self.cell = cell
        self.h = {}
        for i, (rect, ly) in enumerate(ck.pads):
            for ix in range(int((rect[0] - ck.cp - ck.w) // cell), int((rect[2] + ck.cp + ck.w) // cell) + 1):
                for iy in range(int((rect[1] - ck.cp - ck.w) // cell), int((rect[3] + ck.cp + ck.w) // cell) + 1):
                    self.h.setdefault((ix, iy), []).append(i)

    def near(self, p):
        return self.h.get((int(p[0] // self.cell), int(p[1] // self.cell)), ())


def _inside(rect, e):
    return rect[0] - 1e-3 <= e[0] <= rect[2] + 1e-3 and rect[1] - 1e-3 <= e[1] <= rect[3] + 1e-3


def pt_rect(p, r):
    """== seg_rect(p, p, r): distance from a point to an axis rect (0 inside)."""
    x, y = p
    dx = r[0] - x if x < r[0] else (x - r[2] if x > r[2] else 0.0)
    dy = r[1] - y if y < r[1] else (y - r[3] if y > r[3] else 0.0)
    return math.hypot(dx, dy)


def pt_seg_lt(px, py, ax, ay, bx, by, d):
    """seg_seg(p, p, a, b) < d, with an exact bounding-box early exit (distance >= d outside the box grown by d)."""
    if ax < bx:
        if px < ax - d or px > bx + d:
            return False
    elif px < bx - d or px > ax + d:
        return False
    if ay < by:
        if py < ay - d or py > by + d:
            return False
    elif py < by - d or py > ay + d:
        return False
    return seg_seg((px, py), (px, py), (ax, ay), (bx, by)) < d


def _pt_ok(ck, ix, p, layer, net, exempt):
    x0, y0, x1, y1 = ck.bbox
    if not (x0 + ck.gap <= p[0] <= x1 - ck.gap and y0 + ck.gap <= p[1] <= y1 - ck.gap):
        return False
    r = ck.w / 2 + ck.cp
    for i in ix.near(p):
        rect, ly = ck.pads[i]
        if ly and layer not in ly:
            continue
        if exempt_hit(rect, exempt):
            continue
        if getattr(ck, "padnet", None) and ck.padnet[i] == net:
            continue
        if pt_rect(p, rect) < (ck.w / 2 + ck.padc[i] if i in getattr(ck, "padc", ()) else r):
            return False
    for rect, ly in ck.keep:
        if layer in ly and pt_rect(p, rect) < ck.w / 2:
            return False
    px, py = p
    for e in ck.edges:
        if pt_seg_lt(px, py, e[0], e[1], e[2], e[3], ck.gap):
            return False
    for c, e, onet in ck.kept.near(layer, px, py, px, py, ck.w + ck.c):
        need = ck.w + ck.c if onet != net else ck.w
        if pt_seg_lt(px, py, c[0], c[1], e[0], e[1], need - 1e-6):
            return False
    return True


LAST_N = [0]  # E113: nodes expanded by the last search
LAST_CAP = [False]  # E065: did the last failed search stop at its expansion cap (True) or run out of room (False)


def stub(ck, ix, layer, net, P, Q, exempt, step=None, max_exp=6000, confine=None):
    step = step or (ck.w + ck.c) / 2
    if math.dist(P, Q) < 1e-6:
        return [P, Q]
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    okc = {}

    def ok(k):
        v = okc.get(k)
        if v is None:
            q = (P[0] + k[0] * step, P[1] + k[1] * step)
            v = okc[k] = (confine is None or confine(q)) and _pt_ok(ck, ix, q, layer, net, exempt)
        return v

    def pos(k):
        return (P[0] + k[0] * step, P[1] + k[1] * step)

    def finish(k):
        pk = pos(k)
        path = [P] + ([pk] if k != (0, 0) else []) + [Q]
        return path if ck.violations(path, layer, net, exempt=exempt) == 0 else None

    start = (0, 0)
    g = {start: 0.0}
    prev = {}
    pq = [(math.dist(P, Q), 0.0, start)]
    n = 0
    reach = 1.6 * step
    while pq and n < max_exp:
        _, gc, k = heapq.heappop(pq)
        if gc > g.get(k, 1e18):
            continue
        n += 1
        if math.dist(pos(k), Q) <= max(reach, 1e-9) or k == start and False:
            path = [P]
            c = k
            seq = []
            while c != start:
                seq.append(pos(c))
                c = prev[c]
            path += seq[::-1] + [Q]
            path = merge_collinear(path)
            if ck.violations(path, layer, net, exempt=exempt) == 0:
                return path
            continue
        for dx, dy in dirs:
            nk = (k[0] + dx, k[1] + dy)
            cost = gc + step * (SQ2 if dx and dy else 1.0)
            if cost >= g.get(nk, 1e18) or not ok(nk):
                continue
            g[nk] = cost
            prev[nk] = k
            heapq.heappush(pq, (cost + math.dist(pos(nk), Q), cost, nk))
    LAST_CAP[0] = bool(pq) and n >= max_exp
    LAST_N[0] = n
    return None


import os
ESCAPE = os.environ.get("PCB_E091", "0") == "1"  # E091: a failed pad gets a straight exit from its centre


def _pad_rect(ck, P):
    best = None
    for rect, _ly in ck.pads:
        if rect[0] - 1e-3 <= P[0] <= rect[2] + 1e-3 and rect[1] - 1e-3 <= P[1] <= rect[3] + 1e-3:
            if best is None or (rect[2] - rect[0]) * (rect[3] - rect[1]) < (best[2] - best[0]) * (best[3] - best[1]):
                best = rect
    return best


def escape(ck, layer, net, P, Q, exempt):
    """Straight exit from pad centre P along the pad's long axis (both ways, growing length) then straight to Q or
    with one more bend; on `layer`, no via. Legal by ck.violations or None."""
    rect = _pad_rect(ck, P)
    if rect is None:
        return None
    w, h = rect[2] - rect[0], rect[3] - rect[1]
    axes = [(1, 0), (-1, 0)] if w >= h else [(0, 1), (0, -1)]
    st = (ck.w + ck.c) / 2
    for u in axes:
        for k in range(1, 25):
            E = (P[0] + u[0] * k * st, P[1] + u[1] * k * st)
            for path in ([P, E, Q], [P, E, (Q[0], E[1]), Q], [P, E, (E[0], Q[1]), Q]):
                path = merge_collinear(path)
                if len(path) >= 2 and ck.violations(path, layer, net, exempt=exempt) == 0:
                    return path
    return None


def make_pad_to_pad(ix_holder):
    def pad_to_pad(ck, poly, layer, net, a, b, free=False):
        from router.fr_keepout import lanes as L
        if not free and not (L._pad_on_layer(ck, a, layer) and L._pad_on_layer(ck, b, layer)):
            return None
        if "ix" not in ix_holder:
            ix_holder["ix"] = Index(ck)
        ix = ix_holder["ix"]

        def d2(p, q):
            return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
        if d2(a, poly[0]) + d2(b, poly[-1]) > d2(b, poly[0]) + d2(a, poly[-1]):
            a, b = b, a
        ex = (a, b)
        h = stub(ck, ix, layer, net, a, poly[0], ex)
        if h is None and ESCAPE:
            h = escape(ck, layer, net, a, poly[0], ex)
            if h is not None:
                ix_holder["esc_head"] = ix_holder.get("esc_head", 0) + 1
        if h is None:
            ix_holder["fail_head"] = ix_holder.get("fail_head", 0) + 1
            return None
        t = stub(ck, ix, layer, net, b, poly[-1], ex)
        if t is None and ESCAPE:
            t = escape(ck, layer, net, b, poly[-1], ex)
            if t is not None:
                ix_holder["esc_tail"] = ix_holder.get("esc_tail", 0) + 1
        if t is None:
            if os.environ.get("PCB_E129_DUMP"):
                from router.bundle_core import e129_dump
                e129_dump.dump("tail", None, ck, [b, poly[-1]], layer, net, ex)
            ix_holder["fail_tail"] = ix_holder.get("fail_tail", 0) + 1
            return None
        return merge_collinear(h + list(poly)[1:-1] + t[::-1])
    return pad_to_pad


# ---- two-layer direct route with vias (core step 2) ----

def _via_ok(ck, ix, p, net, via):
    """A through via of diameter via[0] at p: clear of every pad (any layer), edge, keep-out, kept copper on both layers."""
    dia = via[0]
    x0, y0, x1, y1 = ck.bbox
    g = ck.gap + (dia - ck.w) / 2
    if not (x0 + g <= p[0] <= x1 - g and y0 + g <= p[1] <= y1 - g):
        return False
    r = dia / 2 + ck.cv
    for i in ix.near(p):
        rect, _ly = ck.pads[i]
        if pt_rect(p, rect) < r:
            return False
    for rect, _ly in ck.keep:
        if pt_rect(p, rect) < dia / 2:
            return False
    px, py = p
    for e in ck.edges:
        if pt_seg_lt(px, py, e[0], e[1], e[2], e[3], g):
            return False
    for ly in ("F.Cu", "B.Cu"):
        for c, e, onet in ck.kept.near(ly, px, py, px, py, dia / 2 + ck.w / 2 + ck.c):
            need = dia / 2 + ck.w / 2 + ck.c if onet != net else dia / 2 + ck.w / 2
            if pt_seg_lt(px, py, c[0], c[1], e[0], e[1], need - 1e-6):
                return False
    for v, onet in getattr(ck, "vias", ()):
        if math.dist(p, v) < dia + ck.c - 1e-6 and onet != net or math.dist(p, v) < dia - 1e-6:
            return False
    return True


def _seg_vs_vias(ck, a, b, net, via):
    need = via[0] / 2 + ck.w / 2 + ck.c
    d = need - 1e-6
    x0, x1 = (a[0] - d, b[0] + d) if a[0] <= b[0] else (b[0] - d, a[0] + d)
    y0, y1 = (a[1] - d, b[1] + d) if a[1] <= b[1] else (b[1] - d, a[1] + d)
    for v, onet in getattr(ck, "vias", ()):
        if v[0] < x0 or v[0] > x1 or v[1] < y0 or v[1] > y1:
            continue  # exact: farther than d from the segment's box
        if onet != net and seg_seg(a, b, v, v) < d:
            return False
    return True


def route2(ck, ix, net, P, Q, via, step=None, max_exp=40000, via_cost=4.0, confine=None, start_layers=None):
    """Pad P to pad Q (centres) on F.Cu/B.Cu with through vias. Returns (runs, vias) where runs = [(layer, poly)]
    or None. Legality of every run is re-checked with ck.violations before returning."""
    from router.fr_keepout import lanes as L
    step = step or (ck.w + ck.c)
    lays = ("F.Cu", "B.Cu")
    sl = list(start_layers) if start_layers else [ly for ly in lays if L._pad_on_layer(ck, P, ly)]
    gl = {ly for ly in lays if L._pad_on_layer(ck, Q, ly)}
    if not sl or not gl:
        return None
    ex = (P, Q)
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    pos = lambda k: (P[0] + k[0] * step, P[1] + k[1] * step)
    okc, vc = {}, {}

    def ok(k, ly):
        key = (k, ly)
        v = okc.get(key)
        if v is None:
            p = pos(k)
            v = okc[key] = (confine is None or confine(p)) and _pt_ok(ck, ix, p, ly, net, ex) and all(
                math.dist(p, vv) >= via[0] / 2 + ck.w / 2 + ck.c - 1e-6 or onet == net for vv, onet in getattr(ck, "vias", ()))
        return v

    def vok(k):
        v = vc.get(k)
        if v is None:
            v = vc[k] = _via_ok(ck, ix, pos(k), net, via)
        return v

    reach = 1.6 * step
    start = [((0, 0), ly) for ly in sl]
    g = {s: 0.0 for s in start}
    prev = {}
    pq = [(math.dist(P, Q), 0.0, s) for s in start]
    heapq.heapify(pq)
    n = 0
    while pq and n < max_exp:
        _, gc, s = heapq.heappop(pq)
        if gc > g.get(s, 1e18):
            continue
        n += 1
        k, ly = s
        if ly in gl and math.dist(pos(k), Q) <= reach:
            res = _build(ck, s, prev, pos, P, Q, ex, via, net)
            if res:
                return res
            continue
        for dx, dy in dirs:
            nk = (k[0] + dx, k[1] + dy)
            ns = (nk, ly)
            cost = gc + step * (SQ2 if dx and dy else 1.0)
            if cost >= g.get(ns, 1e18) or not ok(nk, ly):
                continue
            if not _seg_vs_vias(ck, pos(k), pos(nk), net, via):
                continue
            g[ns] = cost
            prev[ns] = s
            heapq.heappush(pq, (cost + math.dist(pos(nk), Q), cost, ns))
        other = "B.Cu" if ly == "F.Cu" else "F.Cu"
        ns = (k, other)
        cost = gc + via_cost * step
        if cost < g.get(ns, 1e18) and k != (0, 0) and vok(k) and ok(k, other):
            g[ns] = cost
            prev[ns] = s
            heapq.heappush(pq, (cost + math.dist(pos(k), Q), cost, ns))
    LAST_CAP[0] = bool(pq) and n >= max_exp
    LAST_N[0] = n
    return None


def _build(ck, s, prev, pos, P, Q, ex, via, net):
    seq = [s]
    while seq[-1] in prev:
        seq.append(prev[seq[-1]])
    seq.reverse()
    runs, vias = [], []
    cur_ly = seq[0][1]
    pts = [P] + ([pos(seq[0][0])] if seq[0][0] != (0, 0) else [])
    for (k, ly), (k0, ly0) in zip(seq[1:], seq):
        if ly != ly0:
            runs.append((ly0, pts))
            vias.append(pos(k))
            pts = [pos(k)]
            cur_ly = ly
        else:
            pts.append(pos(k))
    pts.append(Q)
    runs.append((cur_ly, pts))
    out = []
    for ly, pl in runs:
        pl = merge_collinear(pl)
        if len(pl) < 2 or ck.violations(pl, ly, net, exempt=ex) != 0:
            return None
        out.append((ly, pl))
    return out, vias
