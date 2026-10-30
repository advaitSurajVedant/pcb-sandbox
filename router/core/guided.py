"""Plan-first core, guided wires (E213 step 1). Run with /usr/bin/python3 (needs pcbnew + scipy). Default off: used only
when launch.py is given --guided (or this file is run by hand).
Lays each planned bundle one wire at a time, in pin order, by an A* on BOTH copper layers (0.05 mm grid, 8 directions,
a via move). Cost (mm) = length + b per bend (45 deg: b, 90 deg: 3b) + v per via + k * (distance of the cell from its lane),
the lane being one pitch beside the previous laid wire of the bundle (for the first wire: within half the bundle's width of
the plan's path). Vias only outside the band round every pad (behind the pin rows). Obstacles: other nets' pads, wires
and vias, the edge, drilled holes at the board's OWN rule (a pad's local clearance, e.g. P8000's NPTH 4.25 mm, is read
from the pad). A wire with no path or no legal path is skipped, never forced.
usage: guided.py <in.kicad_pcb> <plan.json> <out.kicad_pcb> <report.json> [--lock] [--b B] [--v V] [--k K]"""
import heapq
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import pcbnew
from scipy.ndimage import distance_transform_edt

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "escape"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e197_stubs as S  # noqa: E402
import ribbons as R  # noqa: E402
import ribleg  # noqa: E402
from ribleg import _mark_seg  # noqa: E402

MM = S.MM
H = 0.05
BAND = 0.6          # mm: no via within this of any pad edge (behind the pin rows)
MARGIN = 6.0
MAXPOPS = 20000000
CORR, CORR2, END_R = 8.0, 5.0, 8.0   # mm: search only this near the lane / this near the two stub tips
HW = 2.5            # weight on the distance-to-goal term (weighted A*: faster, a little longer)
MAXCELLS = 3000000
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
STEP = [1.0, math.sqrt(2)] * 4
LAY = ["F.Cu", "B.Cu"]
PYL = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}


def set_h(h):
    """grid step (mm) for the next wire's window; ribleg's mask helper reads its own copy"""
    global H
    H = h
    ribleg.H = h


def hole_rule(c, p):
    """track-to-hole clearance (mm) of this pad's hole: the board's rule or the pad's own, the larger"""
    try:
        loc = p.GetLocalClearance()
        loc = int(loc) if loc is not None else 0
    except Exception:  # noqa: BLE001
        loc = 0
    if os.environ.get("E213_NOHOLE"):   # diagnostic only: ignore the pad's own rule
        loc = 0
    return max(c.hole_clr, loc, 0) / MM


class Obst:
    """pads and holes of a board, as boxes / circles, for the mask of one wire"""

    def __init__(self, c):
        self.c = c
        self.edge = []
        for d in c.b.GetDrawings():
            if d.GetLayer() == pcbnew.Edge_Cuts and d.GetClass() != "PCB_TARGET":
                if d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
                    self.edge.append((d.GetStart().x / MM, d.GetStart().y / MM, d.GetEnd().x / MM, d.GetEnd().y / MM))
                else:
                    r = d.GetBoundingBox()
                    x0, y0, x1, y1 = r.GetX() / MM, r.GetY() / MM, r.GetRight() / MM, r.GetBottom() / MM
                    self.edge += [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]
        self.pads = []   # (box, net, on_F, on_B, hole (x, y, r, rule) or None)
        for p in c.pads:
            r = p.GetBoundingBox()
            box = (r.GetX() / MM, r.GetY() / MM, r.GetRight() / MM, r.GetBottom() / MM)
            hs = p.GetDrillSize()
            hole = None
            if hs.x > 0:
                q = S.mm(p.GetPosition())
                hole = (q[0], q[1], max(hs.x, hs.y) / MM / 2, hole_rule(c, p))
            th = hs.x > 0
            self.pads.append((box, p.GetNetname(), p.IsOnLayer(pcbnew.F_Cu) or th, p.IsOnLayer(pcbnew.B_Cu) or th, hole))
        self.track_acc = []   # existing tracks of the input: (layer, a, b, half_w, net)
        for t in c.b.GetTracks():
            if t.GetClass() == "PCB_TRACK":
                self.track_acc.append((LAY[0] if t.GetLayer() == pcbnew.F_Cu else LAY[1], S.mm(t.GetStart()), S.mm(t.GetEnd()),
                                       t.GetWidth() / MM / 2, t.GetNetname()))


def box_mark(m, x0, y0, b, q):
    nx, ny = m.shape
    i0, i1 = max(int((b[0] - q - x0) / H), 0), min(int((b[2] + q - x0) / H) + 2, nx)
    j0, j1 = max(int((b[1] - q - y0) / H), 0), min(int((b[3] + q - y0) / H) + 2, ny)
    if i0 < i1 and j0 < j1:
        m[i0:i1, j0:j1] = True


def circ_mark(m, x0, y0, cx, cy, rad):
    _mark_seg(m, x0, y0, (cx, cy), (cx, cy), rad)


NARROW = os.environ.get("PCB_CORE_NARROW") == "1"   # E238: lane width = pitch - clearance, exact check decides


def eps():
    """mask margin: 0.02 mm normally; under NARROW minus half a cell (the mask only proposes, the exact test decides)"""
    return -H * float(os.environ.get("E238_EPS", "0.75")) if NARROW else 0.02


CORR_N = float(os.environ.get("E238_CORR", "0"))   # E238: corridor half width round the lane (mm); 0 = old corridor
DIRECT_ONLY = False
LITERAL = os.environ.get("PCB_E247_LITERAL") == "1"   # E247: lay the planned lanes exactly, no search; fails say what they hit
DIRECT = os.environ.get("E238_DIRECT", "0") == "1"   # E238: try the lane path itself first
DEAD_N = float(os.environ.get("E238_DEAD", "0.02"))   # E238: free play round the lane centre (mm)
WSLACK = float(os.environ.get("E238_WS", "0"))   # E238: extra width taken off a lane wire for grid rounding (mm)
SAMENET_VIA = 0  # E214 step 4: a new via keeps via pitch from vias of its own net


def build_masks(ob, x0, y0, nx, ny, net, w, via_d, clr, edge_clr, acc, vias):
    """-> (mask F, mask B, via mask): True = a wire centre / via centre may NOT be there"""
    c = ob.c
    E2 = eps()
    q = w / 2 + clr + E2
    qv = via_d / 2 + clr + E2
    mw = [np.zeros((nx, ny), bool), np.zeros((nx, ny), bool)]
    mv = [np.zeros((nx, ny), bool), np.zeros((nx, ny), bool)]
    band = np.zeros((nx, ny), bool)
    for (box, nm, onf, onb, hole) in ob.pads:
        for li, on in ((0, onf), (1, onb)):
            if on and nm != net:
                box_mark(mw[li], x0, y0, box, q)
                box_mark(mv[li], x0, y0, box, qv)
        box_mark(band, x0, y0, box, BAND)
        if hole and nm != net:
            for li in (0, 1):
                circ_mark(mw[li], x0, y0, hole[0], hole[1], hole[2] + hole[3] + w / 2 + E2)
                circ_mark(mv[li], x0, y0, hole[0], hole[1], hole[2] + hole[3] + via_d / 2 + E2)
    for a in ob.edge:
        for li in (0, 1):
            _mark_seg(mw[li], x0, y0, a[:2], a[2:], w / 2 + edge_clr + E2)
            _mark_seg(mv[li], x0, y0, a[:2], a[2:], via_d / 2 + edge_clr + E2)
    for (ly, a, b, hw, nm) in acc + ob.track_acc:
        if nm == net:
            continue
        li = LAY.index(ly)
        _mark_seg(mw[li], x0, y0, a, b, w / 2 + hw + clr + E2)
        _mark_seg(mv[li], x0, y0, a, b, via_d / 2 + hw + clr + E2)
    for (p, nm) in vias:
        if nm == net:
            if SAMENET_VIA:
                circ_mark(mv[0], x0, y0, p[0], p[1], via_d + clr + E2)
                circ_mark(mv[1], x0, y0, p[0], p[1], via_d + clr + E2)
            continue
        for li in (0, 1):
            circ_mark(mw[li], x0, y0, p[0], p[1], w / 2 + via_d / 2 + clr + E2)
            circ_mark(mv[li], x0, y0, p[0], p[1], via_d + clr + E2)
    return mw, mv[0] | mv[1] | band


def astar_py(mw, mvia, lane, s, g, slay, glay, nx, ny, b, v, k):
    """cells s, g = (i, j); slay, glay = allowed layer lists. -> list of (layer, i, j) or None.
    mw: [maskF, maskB] flat bytes (1 = blocked); mvia flat bytes; lane flat float list (penalty mm per mm)"""
    best = {}
    heap = []
    cnt = 0
    gi, gj = g

    def hf(i, j):
        dx, dy = abs(i - gi), abs(j - gj)
        return (max(dx, dy) + 0.41421356 * min(dx, dy)) * H * HW

    for L in slay:
        for d in range(8):
            key = (L, s[0], s[1], d)
            best[key] = (0.0, None)
            heapq.heappush(heap, (hf(*s), cnt, key))
            cnt += 1
    pops = 0
    glset = set(glay)
    done = None
    while heap:
        f, _, st = heapq.heappop(heap)
        gc = best[st][0]
        if f - hf(st[1], st[2]) > gc + 1e-6:
            continue
        L, i, j, d = st
        pops += 1
        if pops > 500000:
            return None, "pops"
        if i == gi and j == gj and L in glset:
            done = st
            break
        m = mw[L]
        for nd in (d, (d + 1) % 8, (d - 1) % 8, (d + 2) % 8, (d - 2) % 8):
            di, dj = DIRS[nd]
            ni, nj = i + di, j + dj
            if not (0 <= ni < nx and 0 <= nj < ny) or m[ni * ny + nj]:
                continue
            if di and dj and (m[(i + di) * ny + j] or m[i * ny + j + dj]):
                continue
            t = (nd - d) % 8
            turn = 0.0 if t == 0 else (b if t in (1, 7) else 3 * b)
            sl = STEP[nd] * H
            ng = gc + sl + turn + k * lane[ni * ny + nj] * sl
            ns = (L, ni, nj, nd)
            o = best.get(ns)
            if o is None or ng < o[0] - 1e-9:
                best[ns] = (ng, st)
                heapq.heappush(heap, (ng + hf(ni, nj), cnt, ns))
                cnt += 1
        if not mvia[i * ny + j]:   # via move: the other layer, same cell, must be free there too
            L2 = 1 - L
            if not mw[L2][i * ny + j]:
                ns = (L2, i, j, d)
                ng = gc + v
                o = best.get(ns)
                if o is None or ng < o[0] - 1e-9:
                    best[ns] = (ng, st)
                    heapq.heappush(heap, (ng + hf(i, j), cnt, ns))
                    cnt += 1
    if done is None:
        return None, "no path"
    path = []
    st = done
    while st is not None:
        path.append((st[0], st[1], st[2]))
        st = best[st][1]
    path.reverse()
    return path, ""


_LIB = [None]


def _lib():
    if _LIB[0] is None:
        import ctypes
        so = Path(__file__).resolve().parent / "libguided_astar.so"
        _LIB[0] = ctypes.CDLL(str(so)) if so.exists() else False
    return _LIB[0]


def astar(mw, mvia, lane, s, g, slay, glay, nx, ny, b, v, k):
    """C++ search when libguided_astar.so is built (scripts/build_guided_c.sh), else the Python one. -> (path, why)"""
    lib = _lib()
    if not lib:
        return astar_py(mw, mvia, lane, s, g, slay, glay, nx, ny, b, v, k)
    import ctypes
    laneb = np.asarray(lane, np.float32)
    out = (ctypes.c_int * 3000000)()
    pops = ctypes.c_long(0)
    lib.astar2.restype = ctypes.c_int
    n = lib.astar2(nx, ny, mw[0], mw[1], mvia, laneb.ctypes.data_as(ctypes.c_void_p), s[0], s[1], sum(1 << x for x in slay),
                   g[0], g[1], sum(1 << x for x in glay), ctypes.c_float(H), ctypes.c_float(b), ctypes.c_float(v),
                   ctypes.c_float(k), ctypes.c_float(HW), ctypes.c_long(MAXPOPS), out, 3000000, ctypes.byref(pops))
    if n == -1:
        return None, "no path"
    if n < 0:
        return None, "pops" if n == -2 else "big"
    return [(out[3 * q], out[3 * q + 1], out[3 * q + 2]) for q in range(n)], ""


def to_runs(path, x0, y0):
    """grid path -> [(layer, [pts mm])], via points between runs"""
    runs, vias = [], []
    cur = [path[0]]
    for a, b_ in zip(path, path[1:]):
        if b_[0] != a[0]:
            runs.append(cur)
            vias.append((x0 + a[1] * H, y0 + a[2] * H))
            cur = [b_]
        else:
            cur.append(b_)
    runs.append(cur)
    out = []
    for r in runs:
        pts = [(x0 + q[1] * H, y0 + q[2] * H) for q in r]
        out.append((LAY[r[0][0]], pts, r))
    return out, vias


def simplify(r, m, ny):
    """r = [(L, i, j)] one layer; line-of-sight shortcuts on mask m (flat bytes); returns cell list"""
    def free(a, b):
        L = max(abs(b[1] - a[1]), abs(b[2] - a[2])) * 2
        for t in range(L + 1):
            u = t / max(L, 1)
            i = int(round(a[1] + (b[1] - a[1]) * u))
            j = int(round(a[2] + (b[2] - a[2]) * u))
            if m[i * ny + j]:
                return False
        return True
    out = [r[0]]
    k = 0
    while k < len(r) - 1:
        nxt = k + 1
        for q in range(len(r) - 1, k + 1, -1):
            if free(r[k], r[q]):
                nxt = q
                break
        out.append(r[nxt])
        k = nxt
    return out


def merge_collinear(r):
    out = [r[0]]
    for k in range(1, len(r) - 1):
        a, b_, c_ = out[-1], r[k], r[k + 1]
        if (b_[1] - a[1]) * (c_[2] - b_[2]) == (b_[2] - a[2]) * (c_[1] - b_[1]):
            continue
        out.append(b_)
    out.append(r[-1])
    return out


def why_not(c, pad, a, b_, w, layer, others):
    """'' if legal else what the segment hits (pads, holes at the pad's own rule, edge, other copper)"""
    sh = S.seg_shape(a, b_, w)
    net = pad.GetNetCode()
    for p in c.pads:
        if p.GetNetCode() == net:
            continue
        if p.IsOnLayer(layer) and sh.Collide(c.pad_shape(p, layer), c.clr):
            return "pad " + p.GetParentFootprint().GetReference() + "/" + p.GetNumber()
        if p.GetDrillSize().x > 0 and sh.Collide(p.GetEffectiveHoleShape(), int(hole_rule(c, p) * MM)):
            return "hole"
    for e in c.edges:
        if sh.Collide(e, c.edge_clr):
            return "edge"
    for osh, onet, olay in others:
        if onet != net and olay == layer and sh.Collide(osh, c.clr):
            global LAST_NET, LAST_HIT
            LAST_NET = onet
            bb = osh.BBox()
            LAST_HIT = (onet, olay, bb.GetCenter().x / MM, bb.GetCenter().y / MM, bb.GetWidth() / MM, bb.GetHeight() / MM)
            return "wire"
    return ""


def via_ok(c, pt, others, net):
    sh = S.seg_shape(pt, pt, int(c.via_d))
    for p in c.pads:
        if p.GetNetCode() == net:
            continue
        for ly in c.cu:
            if p.IsOnLayer(ly) and sh.Collide(c.pad_shape(p, ly), c.clr):
                return False
        if p.GetDrillSize().x > 0 and sh.Collide(p.GetEffectiveHoleShape(), int(hole_rule(c, p) * MM)):
            return False
    for e in c.edges:
        if sh.Collide(e, c.edge_clr):
            return False
    for osh, onet, _ in others:
        if onet != net and sh.Collide(osh, c.clr):
            return False
    return True


def find_stub(c, pad, p, lays, mw, x0, y0, nx, ny, w_iu, accepted):
    """-> (tip (x, y) mm, layer index) : the shortest straight stub out of the pad (8 directions, axes first) that is legal
    by the exact test and ends where the grid mask is free round it; None if none within 3 mm. Needed because between
    fine-pitch pads the legal strip is narrower than the grid."""
    order = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    for L in [0.0] + [0.1 * k for k in range(1, 31)]:
        for (dx, dy) in order:
            if L == 0.0 and (dx, dy) != (1, 0):
                continue
            f = 1.0 if (dx == 0 or dy == 0) else 0.70710678
            tip = (p[0] + dx * L * f, p[1] + dy * L * f)
            i, j = int(round((tip[0] - x0) / H)), int(round((tip[1] - y0) / H))
            if i < 1 or j < 1 or i >= nx - 1 or j >= ny - 1:
                continue
            for li in lays:
                if mw[li][i - 1:i + 2, j - 1:j + 2].any():
                    continue
                if L > 0 and why_not(c, pad, S.v(*p), S.v(*tip), w_iu, PYL[LAY[li]], accepted):
                    continue
                return tip, li
    return None


def lane_field(pts, x0, y0, nx, ny, target, dead, lo_cap=3.0):
    """penalty (mm per mm) per cell: min(max(|D - target| - dead, 0), cap), D = distance from polyline pts"""
    m = np.zeros((nx, ny), bool)
    for a, b_ in zip(pts, pts[1:]):
        L = math.hypot(b_[0] - a[0], b_[1] - a[1])
        n = max(int(L / H), 1)
        for t in range(n + 1):
            i = int(round((a[0] + (b_[0] - a[0]) * t / n - x0) / H))
            j = int(round((a[1] + (b_[1] - a[1]) * t / n - y0) / H))
            if 0 <= i < nx and 0 <= j < ny:
                m[i, j] = True
    if not m.any():
        return np.zeros(nx * ny, np.float32), np.full((nx, ny), 1e3)
    D = distance_transform_edt(~m) * H
    return np.minimum(np.maximum(np.abs(D - target) - dead, 0.0), lo_cap).astype(np.float32).ravel(), D


_BASE = {}


def input_shapes(c):
    """(shape, net code, KiCad layer) of every track and via already on the board"""
    if id(c) not in _BASE:
        out = []
        for t in c.b.GetTracks():
            if t.GetClass() == "PCB_VIA":
                sh = S.seg_shape(t.GetPosition(), t.GetPosition(), t.GetWidth())
                out += [(sh, t.GetNetCode(), pcbnew.F_Cu), (sh, t.GetNetCode(), pcbnew.B_Cu)]
            elif t.GetClass() == "PCB_TRACK":
                out.append((t.GetEffectiveShape(), t.GetNetCode(), t.GetLayer()))
        _BASE[id(c)] = out
    return _BASE[id(c)]


def lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, prm):
    n = bd["wires"]
    rep = dict(nets=bd["nets"], wires=n, laid=0, vias=0, len_mm=0.0, fails=[])
    if bd["plan"] is None:
        rep["why"] = "no plan"
        return [], [], rep
    ea, eb = bd["ends_a"], bd["ends_b"]
    pa = [R.find_pad(c, ea[i], bd["nets"][i]) for i in range(n)]
    pb = [R.find_pad(c, eb[i], bd["nets"][i]) for i in range(n)]
    if any(p is None for p in pa + pb):
        rep["why"] = "pad not found"
        return [], [], rep
    ca = (sum(e[0] for e in ea) / n, sum(e[1] for e in ea) / n)
    cb = (sum(e[0] for e in eb) / n, sum(e[1] for e in eb) / n)
    raw = R.build_poly(bd, ca, cb, grid)
    plan_pts = R.clean(raw)
    if NARROW and CORR_N > 0 and bd.get("dpts"):   # E238: the lane is the designer's own path when we have it
        dp = [(q[0], q[1]) for q in bd["dpts"]]
        plan_pts = [q for k, q in enumerate(dp) if k == 0 or q != dp[k - 1]]
    P =R.Poly(plan_pts) if len(plan_pts) >= 2 else None
    if P is None:
        rep["why"] = "path too short"
        return [], [], rep
    base = input_shapes(c) if NARROW else []   # E238: the exact test also sees the input board's own tracks and vias
    w = max(c.width_of(nm) for nm in bd["nets"]) / MM
    minp =w + c.clr / MM + 0.02
    pit = [x for x in (bd.get("pitch_a"), bd.get("pitch_b")) if x]
    lp = min(max(min(pit) if pit else minp, minp), 3 * minp)
    lp_n = bd.get("lane_pitch") or (min(pit) if pit else 0)
    if NARROW and lp_n:
        lp = lp_n   # E238: lanes at the real pitch, not the class width + clearance
    qa = [P.lateral(*ea[i]) for i in range(n)]
    order = sorted(range(n), key=lambda i: qa[i])
    clr, eclr, via_d = c.clr / MM, c.edge_clr / MM, c.via_d / MM
    prev, gap = None, 0
    for i in order:
        w_iu = c.width_of(bd["nets"][i])
        if NARROW and lp_n:
            w_iu = max(min(w_iu, int((lp_n - c.clr / MM - WSLACK) * MM)), c.minw)
        wmm = w_iu / MM
        net = bd["nets"][i]
        p0, p1 = S.mm(pa[i].GetPosition()), S.mm(pb[i].GetPosition())
        if NARROW and DIRECT and bd.get("dpts"):   # E238: the lane itself, exact (no grid snapping), if it is legal now
            dp = bd["dpts"]
            dlegs, dvias = [], []
            for u_, v_ in zip(dp, dp[1:]):
                if (u_[0], u_[1]) == (v_[0], v_[1]):
                    dvias.append((u_[0], u_[1]))
                else:
                    dlegs.append((LAY[u_[2]], (u_[0], u_[1]), (v_[0], v_[1])))
            dnew, dok, dwhy = [], bool(dlegs), ("nolegs" if not dlegs else "")
            for ly, a_, b_ in dlegs:
                wn_ = why_not(c, pa[i], S.v(*a_), S.v(*b_), w_iu, PYL[ly], base + accepted + dnew)
                if wn_:
                    dok = False
                    dwhy = "%s@%s" % (wn_, ly)
                    if wn_ == "wire":
                        dwhy += "|%s|%s|%.2f,%.2f|%.2fx%.2f" % (LAST_HIT[0], LAST_HIT[1], LAST_HIT[2], LAST_HIT[3], LAST_HIT[4], LAST_HIT[5])
                    if os.environ.get("E238_DIAG") and DIRECT_ONLY:
                        print("DIRECTFAIL", net, ly, [round(x, 2) for x in a_], [round(x, 2) for x in b_], wn_, flush=True)
                    break
                dnew.append((S.seg_shape(S.v(*a_), S.v(*b_), w_iu), pa[i].GetNetCode(), PYL[ly]))
            if dok:
                for vp in dvias:
                    if not via_ok(c, S.v(*vp), base + accepted + dnew, pa[i].GetNetCode()):
                        dok = False
                        dwhy = "via"
                        break
                    sh = S.seg_shape(S.v(*vp), S.v(*vp), int(c.via_d))
                    dnew += [(sh, pa[i].GetNetCode(), pcbnew.F_Cu), (sh, pa[i].GetNetCode(), pcbnew.B_Cu)]
            if dok:
                accepted += dnew
                wires = rep.setdefault("_w", [])
                for ly, a_, b_ in dlegs:
                    wires.append((pa[i].GetNetCode(), ly, a_, b_, w_iu))
                    acc.append((ly, a_, b_, wmm / 2, net))
                    rep["len_mm"] += math.hypot(b_[0] - a_[0], b_[1] - a_[1])
                for vp in dvias:
                    rep.setdefault("_v", []).append((pa[i].GetNetCode(), vp))
                    vias_all.append((vp, net))
                rep["laid"] += 1
                rep["vias"] += len(dvias)
                rep["direct"] = rep.get("direct", 0) + 1
                continue
            if DIRECT_ONLY:
                rep["fails"].append([i, "direct", dwhy] if LITERAL else [i, "direct"])
                continue
        lane_pts = prev if prev is not None else plan_pts
        allp = [p0, p1] + lane_pts
        for pd_ in (pa[i], pb[i]):   # the whole connector / chip: a pin may have to leave it round its end
            fb = pd_.GetParentFootprint().GetBoundingBox(False, False)
            allp += [(fb.GetX() / MM, fb.GetY() / MM), (fb.GetRight() / MM, fb.GetBottom() / MM)]
        x0 = min(q[0] for q in allp) - MARGIN
        y0 = min(q[1] for q in allp) - MARGIN
        for hh in (0.05, 0.1, 0.15, 0.2):   # a long wire's window is coarser (the stubs at the pads stay exact)
            set_h(hh)
            nx = int((max(q[0] for q in allp) + MARGIN - x0) / H) + 2
            ny = int((max(q[1] for q in allp) + MARGIN - y0) / H) + 2
            if nx * ny <= MAXCELLS:
                break
        if nx * ny > MAXCELLS:
            rep["fails"].append([i, "big", nx, ny])
            continue
        rep.setdefault("h_used", {})[str(H)] = rep.get("h_used", {}).get(str(H), 0) + 1
        mw, mvia = build_masks(ob, x0, y0, nx, ny, net, wmm, via_d, clr, eclr, acc, vias_all)
        sl, gl = R.pad_layer(pa[i]), R.pad_layer(pb[i])
        st0 = find_stub(c, pa[i], p0, [LAY.index(sl)] if sl else [0, 1], mw, x0, y0, nx, ny, w_iu, base + accepted)
        st1 = find_stub(c, pb[i], p1, [LAY.index(gl)] if gl else [0, 1], mw, x0, y0, nx, ny, w_iu, base + accepted)
        if st0 is None or st1 is None:
            rep["fails"].append([i, "no stub", "A" if st0 is None else "B"])
            gap += 1
            continue
        t0, l0 = st0
        t1, l1 = st1
        s = (int(round((t0[0] - x0) / H)), int(round((t0[1] - y0) / H)))
        g = (int(round((t1[0] - x0) / H)), int(round((t1[1] - y0) / H)))
        if prev is None:
            lane, D = lane_field(lane_pts, x0, y0, nx, ny, 0.0, DEAD_N if NARROW and CORR_N > 0 else (n / 2) * lp + 0.3)
        else:
            lane, D = lane_field(lane_pts, x0, y0, nx, ny, lp * (gap + 1), 0.05)
        slay, glay = [l0], [l1]
        ii, jj = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
        near_end = ((ii - s[0]) ** 2 + (jj - s[1]) ** 2 < (END_R / H) ** 2) | ((ii - g[0]) ** 2 + (jj - g[1]) ** 2 < (END_R / H) ** 2)
        if NARROW and CORR_N > 0:   # E238: stay on the lane (the designer's path), also near the ends
            out_c = ~((D <= CORR_N) | (near_end & (D <= 3 * CORR_N)))
        else:
            out_c = ~((D <= (CORR if prev is None else CORR2)) | near_end)
        mw_full = [mw[0].copy(), mw[1].copy()]
        mw = [mw[0] | out_c, mw[1] | out_c]
        for li in (0, 1):
            for cc in (s, g):
                mw[li][cc[0], cc[1]] = False
        mwb = [bytes(mw[0].ravel()), bytes(mw[1].ravel())]
        path, why = astar(mwb, bytes(mvia.ravel()), lane, s, g, slay, glay, nx, ny, prm["b"], prm["v"], prm["k"])
        if path is None and prm.get("wide", 1):   # the corridor may be what walls it: search the whole window
            for li in (0, 1):
                for cc in (s, g):
                    mw_full[li][cc[0], cc[1]] = False
            mwb = [bytes(mw_full[0].ravel()), bytes(mw_full[1].ravel())]
            path, why = astar(mwb, bytes(mvia.ravel()), lane, s, g, slay, glay, nx, ny, prm["b"], prm["v"], prm["k"])
            if path is not None:
                rep["wide"] = rep.get("wide", 0) + 1
        if path is None:
            # what walls it: our own earlier copper, or the board (pads, holes, edge, via band)?
            mw2, mvia2 = build_masks(ob, x0, y0, nx, ny, net, wmm, via_d, clr, eclr, [], [])
            mw2 = [mw2[0] | out_c, mw2[1] | out_c]
            for li in (0, 1):
                for cc in (s, g):
                    mw2[li][cc[0], cc[1]] = False
            p2, why2 = astar([bytes(mw2[0].ravel()), bytes(mw2[1].ravel())], bytes(mvia2.ravel()), lane, s, g, slay, glay, nx, ny,
                             prm["b"], prm["v"], prm["k"])
            rep["fails"].append([i, why, "own copper" if p2 is not None else "board", [round(t0[0], 1), round(t0[1], 1)],
                                 [round(t1[0], 1), round(t1[1], 1)], len(slay) and slay[0], glay[0]])
            gap += 1
            continue
        runs, vlist = to_runs(path, x0, y0)
        tried = []
        for mode in ("los", "raw"):
            legs, ok, new = [], True, []
            for (ly, pts, cells) in runs:
                cl = cells
                if mode == "los":
                    cl = simplify(cells, mwb[LAY.index(ly)], ny)
                cl = merge_collinear(cl) if len(cl) > 2 else cl
                pp = [(x0 + q[1] * H, y0 + q[2] * H) for q in cl]
                if cells is runs[0][2]:
                    pp = ([p0] if t0 != p0 else []) + [t0] + pp[1:]
                if cells is runs[-1][2]:
                    pp = pp[:-1] + [t1] + ([p1] if t1 != p1 else [])
                for a_, b_ in zip(pp, pp[1:]):
                    if a_ != b_:
                        legs.append((ly, a_, b_))
            for ly, a_, b_ in legs:
                wn = why_not(c, pa[i], S.v(*a_), S.v(*b_), w_iu, PYL[ly], base + accepted + new)
                if wn:
                    ok = False
                    tried.append([mode, wn.split(" ")[0], ly, [round(a_[0], 2), round(a_[1], 2)]])
                    break
                new.append((S.seg_shape(S.v(*a_), S.v(*b_), w_iu), pa[i].GetNetCode(), PYL[ly]))
            if ok:
                for vp in vlist:
                    if not via_ok(c, S.v(*vp), base + accepted + new, pa[i].GetNetCode()):
                        ok = False
                        tried.append([mode, "via", [round(vp[0], 2), round(vp[1], 2)]])
                        break
                    sh = S.seg_shape(S.v(*vp), S.v(*vp), int(c.via_d))
                    new += [(sh, pa[i].GetNetCode(), pcbnew.F_Cu), (sh, pa[i].GetNetCode(), pcbnew.B_Cu)]
            if ok:
                break
        if not ok:
            rep["fails"].append([i, "illegal", tried])
            gap += 1
            continue
        accepted += new
        wires = rep.setdefault("_w", [])
        for ly, a_, b_ in legs:
            wires.append((pa[i].GetNetCode(), ly, a_, b_, w_iu))
            acc.append((ly, a_, b_, wmm / 2, net))
            rep["len_mm"] += math.hypot(b_[0] - a_[0], b_[1] - a_[1])
        for vp in vlist:
            rep.setdefault("_v", []).append((pa[i].GetNetCode(), vp))
            vias_all.append((vp, net))
        rep["laid"] += 1
        rep["vias"] += len(vlist)
        prev = [legs[0][1]] + [b_ for _, _, b_ in legs]
        gap = 0
    w_out, v_out = rep.pop("_w", []), rep.pop("_v", [])
    rep["len_mm"] = round(rep["len_mm"], 1)
    return w_out, v_out, rep


def _pseg(p, a, b):
    """distance from point p to segment a-b and the nearest point"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    q = (a[0] + t * dx, a[1] + t * dy)
    return math.hypot(p[0] - q[0], p[1] - q[1]), q


def _near_lane(p, lay, ref):
    """nearest point of the reference lane (same layer) to p: (distance, point)"""
    best = (1e9, None)
    for u, v in zip(ref, ref[1:]):
        if u[2] != lay or v[2] != lay or (u[0], u[1]) == (v[0], v[1]):
            continue
        d, q = _pseg(p, u, v)
        if d < best[0]:
            best = (d, q)
    return best


def ribbon_push(pts, refs, vrefs, req, vreq, net=None, cap=0.8):
    """E238 step 3: move the corners of lane pts away from the lanes in refs (laid before it, any bus) until every corner and
    segment middle is req (centre to centre) from them and vreq from their vias; the two pin ends stay, a via moves with its
    two layer points. None if it needs more than cap."""
    q = [list(x) for x in pts]
    xs, ys = [x[0] for x in q], [x[1] for x in q]
    box = (min(xs) - cap - 1, min(ys) - cap - 1, max(xs) + cap + 1, max(ys) + cap + 1)
    refs = [r for n_, r in refs if n_ != net]
    vrefs = [(x, y) for n_, x, y in vrefs if n_ != net]
    near = [r for r in refs if not (max(x[0] for x in r) < box[0] or min(x[0] for x in r) > box[2]
                                    or max(x[1] for x in r) < box[1] or min(x[1] for x in r) > box[3])]
    nv = [v for v in vrefs if box[0] <= v[0] <= box[2] and box[1] <= v[1] <= box[3]]
    if not near and not nv:
        return q
    fixed = [True] + [False] * (len(q) - 2) + [True]
    twin = {}
    for j in range(len(q) - 1):
        if (q[j][0], q[j][1]) == (q[j + 1][0], q[j + 1][1]):
            twin[j], twin[j + 1] = j + 1, j
            if fixed[j] or fixed[j + 1]:
                fixed[j] = fixed[j + 1] = True
    for _ in range(80):
        moved = False
        disp = {}
        probes = [(j, j, q[j][:2], q[j][2], vreq if j in twin else req) for j in range(len(q))]
        for j in range(len(q) - 1):
            if (q[j][0], q[j][1]) != (q[j + 1][0], q[j + 1][1]) and q[j][2] == q[j + 1][2]:
                ln_ = math.hypot(q[j + 1][0] - q[j][0], q[j + 1][1] - q[j][1])
                nn_ = min(max(int(ln_ / 0.4), 3), 40)
                for f in [(m_ + 0.5) / nn_ for m_ in range(nn_)]:
                    probes.append((j, j + 1, (q[j][0] + f * (q[j + 1][0] - q[j][0]), q[j][1] + f * (q[j + 1][1] - q[j][1])), q[j][2], req))
        for ja, jb, p, lay, rq in probes:
            cand = []
            for r in near:
                d, nq = _near_lane(p, lay, r)
                if nq is not None:
                    cand.append((d - rq, nq))
            for v in nv:   # another net's via: copper on both layers
                cand.append((math.hypot(p[0] - v[0], p[1] - v[1]) - (vreq if ja == jb and ja in twin else vreq), v))
            if not cand:
                continue
            gap, nq = min(cand, key=lambda t: t[0])
            if gap >= -1e-4:
                continue
            d = math.hypot(p[0] - nq[0], p[1] - nq[1])
            if d < 1e-6:
                continue
            ux, uy = (p[0] - nq[0]) / d, (p[1] - nq[1]) / d
            sh = -gap + 0.0005
            mv = {ja, jb}
            mv |= {twin[j] for j in mv if j in twin}
            mv = {j for j in mv if not fixed[j]}
            if not mv:
                continue
            for j in mv:   # the biggest push a corner is asked for this round, not the sum of them
                if math.hypot(*disp.get(j, (0, 0))) < sh:
                    disp[j] = (ux * sh, uy * sh)
            moved = True
        for j, (dx_, dy_) in disp.items():
            q[j][0] += dx_
            q[j][1] += dy_
        if not moved:
            break
    for j in range(len(q)):
        if math.hypot(q[j][0] - pts[j][0], q[j][1] - pts[j][1]) > cap:
            if os.environ.get("E238_DIAG"):
                print("RIBBON cap", j, [round(x, 2) for x in pts[j]], [round(x, 2) for x in q[j]], "iters", _, flush=True)
            return None
    return q


def ribbon_regularise(c, bundles, rev=False):
    """E238 step 3: each bus (wires sharing a 'bundle' number, in pin order) as one ribbon: every lane is pushed off the lanes
    laid before it (its neighbour in the ribbon, other buses, their vias) to the legal pitch (class width + class clearance),
    so the whole ribbon shifts sideways as a group where the designer's lanes were tighter than that. Rewrites bd['dpts'] of the
    wires that move. Returns how many moved."""
    groups = {}
    for k, bd in enumerate(bundles):
        if bd.get("dpts"):
            groups.setdefault(bd["bundle"] if bd.get("bundle") is not None else ("s", k), []).append(bd)
    req = max(c.width_of(nm) for bd in bundles for nm in bd["nets"]) / MM + c.clr / MM + 0.003
    vreq = c.via_d / MM / 2 + c.width_of(bundles[0]["nets"][0]) / MM / 2 + c.clr / MM + 0.003
    moved = 0
    refs, vrefs = [], []
    for g in groups.values():
        g = g[::-1] if rev else g
        for bd in g:
            pts = [list(x) for x in bd["dpts"]]
            nq = ribbon_push(pts, refs, vrefs, req, vreq, bd["nets"][0])
            if nq is None:
                if os.environ.get("E238_DIAG"):
                    print("RIBBON none", bd["nets"][0], bd.get("bundle"), flush=True)
                nq = pts
            elif nq != pts:
                moved += 1
            bd["dpts"] = nq
            refs.append((bd["nets"][0], nq))
            vrefs += [(bd["nets"][0], x[0], x[1]) for j, x in enumerate(nq[:-1]) if (x[0], x[1]) == (nq[j + 1][0], nq[j + 1][1])]
    return moved


def lay_two_pass(c, ob, bundles, accepted, acc, vias_all, grid, prm):
    """E238: pass 1 lays every wire that has an exact legal lane (its own path), pass 2 searches for the rest round them"""
    global DIRECT_ONLY, DIRECT
    if NARROW and os.environ.get("E238_RIBBON") in ("1", "-1"):
        rep_n = ribbon_regularise(c, bundles, rev=os.environ["E238_RIBBON"] == "-1")
        print("ribbon moved", rep_n, flush=True)
    DIRECT_ONLY, DIRECT = True, True
    res = [lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, prm) for bd in bundles]
    DIRECT_ONLY, DIRECT = False, False
    for k, bd in enumerate(bundles):
        if res[k][2]["laid"] == 0:
            res[k] = lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, prm)
    return res


UNLOCK_W, UNLOCK_V = set(), set()   # E216: rescued wires/vias left unlocked (TRUNK arm)
UNLOCK_ON = 0
MINSEG = 0  # E216: drop segments shorter than the track width (off-grid stubs -> copper slivers)


LAST_NET = None
LAST_HIT = None
NET2B = {}


def run(src, planf, dst, repf, lock=False, prm=None, layfn=None, layall=None):
    prm = prm or dict(b=0.3, v=5.0, k=0.5)
    t0 = time.time()
    plan = json.loads(Path(planf).read_text())
    c = S.Ctx(src)
    ob = Obst(c)
    accepted, acc, vias_all = [], [], []
    if os.environ.get("E223_VIAS") == "1":   # E223 (default off): vias already on the board are obstacles too (a routed board)
        vias_all += [(S.mm(t.GetPosition()), t.GetNetname()) for t in c.b.GetTracks() if t.GetClass() == "PCB_VIA"]
    allw, allv, reps = [], [], []
    global NET2B
    first = [int(x) for x in os.environ.get("E217_FIRST", "").split(",") if x != ""]
    if first:   # E217: move these bundles to the front of the lay order
        o = first + [k for k in range(len(plan["bundles"])) if k not in first]
        plan["bundles"] = [plan["bundles"][k] for k in o]
    else:
        o = list(range(len(plan["bundles"])))
    NET2B = {}
    for k, bd_ in enumerate(plan["bundles"]):
        for nm_ in bd_["nets"]:
            NET2B[c.b.FindNet(nm_).GetNetCode() if c.b.FindNet(nm_) else nm_] = o[k]
    res = layall(c, ob, plan["bundles"], accepted, acc, vias_all, plan["grid"], prm) if layall else None
    for k, bd in enumerate(plan["bundles"]):
        t1 = time.time()
        w, v, r = res[k] if res else (layfn or lay_bundle)(c, ob, bd, accepted, acc, vias_all, plan["grid"], prm)
        r["s"] = round(time.time() - t1, 1)
        r["idx"] = o[k]
        allw += w
        allv += v
        reps.append(r)
    if MINSEG:
        allw = [x for x in allw if math.dist(x[2], x[3]) >= x[4] / MM]
    for net, ly, p0, p1, w in allw:
        t = pcbnew.PCB_TRACK(c.b)
        t.SetStart(S.v(*p0))
        t.SetEnd(S.v(*p1))
        t.SetWidth(w)
        t.SetLayer(PYL[ly])
        t.SetNetCode(net)
        t.SetLocked(bool(lock) and (net, ly, tuple(p0), tuple(p1)) not in UNLOCK_W)
        c.b.Add(t)
    nc = c.b.GetDesignSettings().m_NetSettings.GetDefaultNetclass()
    for net, p in allv:
        vv = pcbnew.PCB_VIA(c.b)
        vv.SetPosition(S.v(*p))
        vv.SetWidth(c.via_d)
        vv.SetDrill(nc.GetViaDrill())
        vv.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        vv.SetNetCode(net)
        vv.SetLocked(bool(lock) and (net, tuple(p)) not in UNLOCK_V)
        c.b.Add(vv)
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    pcbnew.SaveBoard(str(dst), c.b)
    src = Path(src)
    for ext in (".kicad_pro", ".kicad_dru"):
        if src.with_suffix(ext).exists() and src.with_suffix(ext).resolve() != dst.with_suffix(ext).resolve():
            shutil.copyfile(src.with_suffix(ext), dst.with_suffix(ext))
    tot = sum(r["wires"] for r in reps)
    laid = sum(r["laid"] for r in reps)
    summ = dict(bundles=len(reps), wires_planned=tot, wires_laid=laid, share=round(laid / max(tot, 1), 3),
                copper_segments=len(allw), vias=len(allv), len_mm=round(sum(r["len_mm"] for r in reps), 1),
                params=prm, s=round(time.time() - t0, 1), locked=bool(lock))
    Path(repf).write_text(json.dumps(dict(summary=summ, bundles=reps), indent=1))
    return summ


def main():
    a = sys.argv[1:]
    lock = "--lock" in a
    if "--nohole" in a:   # diagnostic: ignore pads' own hole rule
        os.environ["E213_NOHOLE"] = "1"
    prm = dict(b=0.3, v=5.0, k=0.5)
    for key in prm:
        if "--" + key in a:
            prm[key] = float(a[a.index("--" + key) + 1])
    pos = []
    skip = False
    for k, x in enumerate(a):
        if skip:
            skip = False
        elif x in ("--b", "--v", "--k"):
            skip = True
        elif not x.startswith("--"):
            pos.append(x)
    print(json.dumps(run(pos[0], pos[1], pos[2], pos[3], lock, prm)))


if __name__ == "__main__":
    main()

