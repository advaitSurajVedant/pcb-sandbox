"""E278 (--lane-ribbon): lay neighbouring same-part bundles as one laned ribbon by grid search (needs pcbnew).
    /usr/bin/python3 -m router.fr_keepout.lane_ribbon_lay <input.kicad_pcb> <ribbon.kicad_pcb>   -> one JSON line
Groups: bundles that share a part, sit side by side in its row (<= 3 pitches), same pitch, far directions within 45 degrees and
a non-crossing far order. Per group: a centreline path (8 headings, 0.25 mm grid, the whole ribbon width swept against pads of
other nets, the board edge band and ribbons already laid) from 1.5 mm past the shared row's pad field to 1.5 mm before the far
pads; lanes at wire pitch offset from it. Output: the lane copper on ribbon.kicad_pcb and, per lane, its net, pins, ends and
the polyline (lane_ribbon.py turns that into DSN stand-ins)."""
import heapq, importlib.util, json, math, sys, time
T0 = time.time()
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation, label
from scipy.spatial import cKDTree
import pcbnew

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = ap; spec.loader.exec_module(ap)
G = float(__import__("os").environ.get("E350_G", "0.25"))
E350 = __import__("os").environ.get("E350_FIX", "") == "1"   # E350: pads enter the search as the exact segment-to-polygon distance (one clearance), not a grown raster
tomm, mm = pcbnew.ToMM, pcbnew.FromMM
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
MIN_RUN = 2.0
EXACT = __import__("os").environ.get("E338_EXACT", "") == "1"   # E338: grid only proposes cells; the exact check decides (no doubled clearance)
SHORT = __import__("os").environ.get("E318_SHORT", "") == "1"   # E318: short groups are laid as direct pin-to-pin lanes
MAX_POPS = 400000
POPS_INFO = [0, 0]   # E364: cap and pops used by the last search
SEARCH_WHY = [""]   # E348: why the last search() returned None
E340_ARM = __import__("os").environ.get("E340_ARM", "")   # E340: "" = as before | R = designer wires as proposals | F = designer within 3 mm of the pins
E340_LOG = E340_ARM != "" or __import__("os").environ.get("E340_LOG", "") == "1"   # log every failed exact check: kind, pad overlap depth, distance to the pin rows
STOPS = []
GRP = [None]
DIRECT = [False]   # E340: stops of short pin-to-pin groups are not counted (all arms lay them the same way)


def _c460(it):
    import collections
    return collections.Counter(it)


def _stop(kind, pts=None, box=None):
    if not E340_LOG or DIRECT[0]:
        return
    d = dict(kind=kind)
    if box is not None:
        l_, r_, t_, b_ = box
        q = pts[(pts[:, 0] > l_) & (pts[:, 0] < r_) & (pts[:, 1] > t_) & (pts[:, 1] < b_)]
        if len(q):
            dep = np.minimum.reduce([q[:, 0] - l_, r_ - q[:, 0], q[:, 1] - t_, b_ - q[:, 1]])
            kk = int(dep.argmax()); d["depth"] = float(dep[kk])
            if GRP[0] is not None and len(GRP[0]):
                d["dist"] = float(np.hypot(GRP[0][:, 0] - q[kk, 0], GRP[0][:, 1] - q[kk, 1]).min())
    STOPS.append(d)
E346P = __import__("os").environ.get("E346_PLAN", "") == "1"   # E346 arm P: plan = every bundle pin pair (tree nets once per pair), designer path replayed on short groups too
E375S = __import__("os").environ.get("E375_SSHAPE", "") == "1"   # E375: S-shaped candidates for direct pin-to-pin wires
E343 = __import__("os").environ.get("E343_PADFIX", "") == "1"   # E343: pad check against the true pad polygon (unset = bounding box as before)
CAUSES = []
WMIN = [0.15]
_PP = {}


def _padpoly(pd, layer):
    """outlines of the pad's true shape on the layer as arrays of (x, y) mm."""
    k = (id(pd), layer)
    if k not in _PP:
        ps = pcbnew.SHAPE_POLY_SET()
        pd.TransformShapeToPolygon(ps, layer, 0, 5000, pcbnew.ERROR_OUTSIDE)
        _PP[k] = [np.array([(ps.Outline(i).CPoint(j).x / 1e6, ps.Outline(i).CPoint(j).y / 1e6) for j in range(ps.Outline(i).PointCount())])
                  for i in range(ps.OutlineCount())]
    return _PP[k]


def _poly_dist(outs, pts):
    """smallest distance from the points to the filled outlines (0 inside)."""
    best = np.full(len(pts), 1e9)
    for O in outs:
        A, B = O, np.roll(O, -1, axis=0)
        AB = B - A
        L2 = np.maximum((AB ** 2).sum(1), 1e-18)
        t = np.clip(((pts[:, None, :] - A[None]) * AB[None]).sum(2) / L2[None], 0, 1)
        dv = pts[:, None, :] - (A[None] + t[..., None] * AB[None])
        d = np.hypot(dv[..., 0], dv[..., 1]).min(1)
        x, y = pts[:, 0:1], pts[:, 1:2]
        dy = np.where(B[None, :, 1] == A[None, :, 1], 1e-18, B[None, :, 1] - A[None, :, 1])
        cr = ((A[None, :, 1] > y) != (B[None, :, 1] > y)) & (x < (B[None, :, 0] - A[None, :, 0]) * (y - A[None, :, 1]) / dy + A[None, :, 0])
        d = np.where(cr.sum(1) % 2 == 1, 0.0, d)
        best = np.minimum(best, d)
    return best


def _cause(pd, layer, pts, w, clr, wmin):
    """why the bbox test stopped: shape (true polygon clears it), width (clears at the board's min width), real."""
    d = float(_poly_dist(_padpoly(pd, layer), pts).min())
    if d >= w / 2 + clr + 0.001:
        return "shape"
    if d >= wmin / 2 + clr + 0.001:
        return "width"
    return "real"
DBG = []
CUR_OWN = []   # E318: net codes of the polys being validated (per lane), [] = old behaviour
MAX_START_SHIFT = 3.0


def centroid(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def groups_of(bundles):
    info = []
    for i, b in enumerate(bundles):
        ea, eb = b["ends_a"], b["ends_b"]
        info.append(dict(i=i, parts={b["a"]: (ea, eb, b["pitch_a"]), b["b"]: (eb, ea, b["pitch_b"])}))
    par = list(range(len(bundles)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    byp = {}
    for d in info:
        for p in d["parts"]:
            byp.setdefault(p, []).append(d["i"])
    for p, ids in byp.items():
        for ia in range(len(ids)):
            for ib in range(ia + 1, len(ids)):
                A, B = ids[ia], ids[ib]
                (sa, fa, pa), (sb, fb, pb) = info[A]["parts"][p], info[B]["parts"][p]
                if abs(pa - pb) > 0.1 * max(pa, pb):
                    continue
                if min(math.hypot(x[0] - y[0], x[1] - y[1]) for x in sa for y in sb) > 3 * max(pa, pb):
                    continue
                ca, cb, fca, fcb = centroid(sa), centroid(sb), centroid(fa), centroid(fb)
                ua = (fca[0] - ca[0], fca[1] - ca[1]); ub = (fcb[0] - cb[0], fcb[1] - cb[1])
                na, nb = math.hypot(*ua), math.hypot(*ub)
                if na < 1e-6 or nb < 1e-6 or (ua[0] * ub[0] + ua[1] * ub[1]) / (na * nb) < 0.7:
                    continue
                ux, uy = ua[0] / na + ub[0] / nb, ua[1] / na + ub[1] / nb
                n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
                side = lambda c: -uy * c[0] + ux * c[1]
                if (side(ca) - side(cb)) * (side(fca) - side(fcb)) <= 0:
                    continue
                par[find(A)] = find(B)
    gr = {}
    for i in range(len(bundles)):
        gr.setdefault(find(i), []).append(i)
    return list(gr.values())


def _dense(pl):
    pts = []
    for (x1, y1), (x2, y2) in zip(pl, pl[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        m = max(1, int(L / 0.05))
        pts += [(x1 + (x2 - x1) * q / m, y1 + (y2 - y1) * q / m) for q in range(m + 1)]
    return np.array(pts)


def paint(mask, i, j, d, width):
    dx, dy = DIRS[d]
    nrm = math.hypot(dx, dy); px, py = -dy / nrm, dx / nrm
    h = int(width / 2 / G) + 1
    for k in range(-h, h + 1):
        ii, jj = int(round(i + py * k)), int(round(j + px * k))
        if 0 <= ii < mask.shape[0] and 0 <= jj < mask.shape[1]:
            mask[ii, jj] = True


def path_dirs(path):
    ds = []
    for a, b in zip(path, path[1:] + [path[-1]]):
        v = (int(np.sign(b[1] - a[1])), int(np.sign(b[0] - a[0])))
        ds.append(DIRS.index(v) if v in DIRS else 0)
    return ds


def line_elem(d, width):
    dx, dy = DIRS[d]
    nrm = math.hypot(dx, dy); px, py = -dy / nrm, dx / nrm
    h = int(width / 2 / G) + (0 if EXACT else 1)
    e = np.zeros((2 * h + 3, 2 * h + 3), bool)
    for k in range(-h - 1, h + 2):
        for t in (-0.5, 0, 0.5):
            e[int(round(h + 1 + py * (k + t))), int(round(h + 1 + px * (k + t)))] = True
    return e


_LD = {}


def _shift(A, dy, dx):
    """A moved by (dy, dx), zero fill."""
    R = np.zeros_like(A)
    h, w = A.shape
    if abs(dy) >= h or abs(dx) >= w:
        return R
    R[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = A[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return R


def _line_dil(Dm, ft, fk):
    """binary_dilation by a one-cell-wide lattice line, by doubling shifts (log n ORs) instead of scipy's n-point structure."""
    if fk not in _LD:
        ys, xs = np.nonzero(ft)
        K = ft.shape[0] // 2
        offs = sorted(zip((ys - K).tolist(), (xs - K).tolist()))
        info = None
        if len(offs) >= 2:
            a = (offs[1][0] - offs[0][0], offs[1][1] - offs[0][1])
            if max(abs(a[0]), abs(a[1])) == 1 and all((offs[i + 1][0] - offs[i][0], offs[i + 1][1] - offs[i][1]) == a for i in range(len(offs) - 1)):
                info = (offs[0], a, len(offs))
        elif len(offs) == 1:
            info = (offs[0], (0, 1), 1)
        _LD[fk] = info
    info = _LD[fk]
    if info is None:
        return binary_dilation(Dm, structure=ft)
    (y0, x0), (ay, ax), n = info
    P_ = n + abs(y0) + abs(x0)   # pad so shifted-out cells can come back
    Dp = np.pad(Dm, P_)
    cur = _shift(Dp, y0, x0)
    cov = 1
    while cov < n:
        st = min(cov, n - cov)
        cur = cur | _shift(cur, st * ay, st * ax)
        cov += st
    return cur[P_:-P_, P_:-P_]

def _search_impl(obst, Wr, s, e, turn=0.5, free=None, lab=None, guide=None, pen=None):
    if free is None:
        free = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]
    H, W = obst.shape
    SEARCH_WHY[0] = "ok"
    if not (0 <= s[0] < H and 0 <= s[1] < W and 0 <= e[0] < H and 0 <= e[1] < W):
        SEARCH_WHY[0] = "outside"; return None
    if not any(free[d][s] for d in range(8)) or not any(free[d][e] for d in range(8)):
        SEARCH_WHY[0] = "end_blocked"; return None
    if lab is not None:   # exact prune: a path needs start and goal in one connected piece of the cells any direction can use
        r = int(0.3 / G) + 1
        win = lab[max(e[0] - r, 0):e[0] + r + 1, max(e[1] - r, 0):e[1] + r + 1]
        if lab[s] == 0 or not (win == lab[s]).any():
            SEARCH_WHY[0] = "disconnected"; return None
    rg = 0.3 / G
    def hh(i, j):   # admissible A* bound: octile distance to the goal disc (step costs 1 / 1.414)
        a, b = abs(i - e[0]), abs(j - e[1])
        return max(0.0, (max(a, b) + 0.414 * min(a, b)) - 1.5 * rg) * (0.3 if guide is not None else 1.0)
    pq = [(hh(*s), 0.0, s, -1)]; dist = {(s, -1): 0.0}; prev = {}
    goal = None
    pops = 0
    cap = MAX_POPS
    _k = float(__import__("os").environ.get("E364_POPSCALE", "0") or 0)
    if _k > 0:   # E364: cap grows with leg length (octile cells) x layers searched (1 per search call)
        _a, _b = abs(s[0] - e[0]), abs(s[1] - e[1])
        cap = max(MAX_POPS, int(_k * (max(_a, _b) + 0.414 * min(_a, _b))))
    POPS_INFO[0] = cap
    while pq:
        _f, c, cell, d0 = heapq.heappop(pq)
        pops += 1
        POPS_INFO[1] = pops
        if pops > cap:   # a search that floods the board without reaching the goal is a failure; stop it
            SEARCH_WHY[0] = "max_pops"; return None
        if dist.get((cell, d0), 1e18) < c:
            continue
        if math.hypot(cell[0] - e[0], cell[1] - e[1]) * G <= 0.3:
            goal = (cell, d0); break
        for d, (dx, dy) in enumerate(DIRS):
            ni, nj = cell[0] + dy, cell[1] + dx
            if not (0 <= ni < H and 0 <= nj < W) or not free[d][ni, nj] or not free[d][cell]:
                continue
            nc = c + (1.414 if dx and dy else 1.0) * (0.3 if guide is not None and guide[ni, nj] else 1.0) * (10.0 if pen is not None and pen[ni, nj] else 1.0) + (turn if d0 >= 0 and d != d0 else 0.0)
            if nc < dist.get(((ni, nj), d), 1e18):
                dist[((ni, nj), d)] = nc; prev[((ni, nj), d)] = (cell, d0)
                heapq.heappush(pq, (nc + hh(ni, nj), nc, (ni, nj), d))
    if goal is None:
        SEARCH_WHY[0] = "exhausted"; return None
    path = []; k = goal
    while k in prev:
        path.append(k[0]); k = prev[k]
    path.append(s)
    return path[::-1]


E460_LOG = __import__("os").environ.get("E460_LOG", "") == "1"   # E460: reason log per group (diagnosis only, no behaviour change)
SWL = []


def search(*a, **k):
    r = _search_impl(*a, **k)
    if E460_LOG:
        SWL.append(SEARCH_WHY[0] if r is None else ("short" if len(r) * G < MIN_RUN else "found"))
    return r


def corners(pts_dirs):
    """cell path -> list of (x_cell, y_cell, dir) runs: [(start, end, dir)] in cell coords (i, j)."""
    runs = []
    for (c, d) in pts_dirs:
        if runs and runs[-1][2] == d:
            runs[-1][1] = c
        else:
            if runs:
                runs[-1][1] = c
            runs.append([c, c, d])
    return runs


def offset_poly(runs, X0, Y0, off):
    """polyline of the path shifted by off mm to the left of travel (intersecting the shifted runs)."""
    segs = []
    for a, b, d in runs:
        ax, ay = X0 + a[1] * G, Y0 + a[0] * G
        bx, by = X0 + b[1] * G, Y0 + b[0] * G
        dx, dy = DIRS[d]; n = math.hypot(dx, dy)
        nx, ny = -dy / n, dx / n
        segs.append(((ax + nx * off, ay + ny * off), (bx + nx * off, by + ny * off)))
    pts = [segs[0][0]]
    for s1, s2 in zip(segs, segs[1:]):
        (x1, y1), (x2, y2) = s1; (x3, y3), (x4, y4) = s2
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-9:
            pts.append(s1[1]); continue
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        pts.append((x1 + t * (x2 - x1), y1 + t * (y2 - y1)))
    pts.append(segs[-1][1])
    return pts


def simplify(pts, tol):
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    L = math.hypot(x2 - x1, y2 - y1) or 1e-9
    dm, im = -1, 0
    for i in range(1, len(pts) - 1):
        d = abs((x2 - x1) * (y1 - pts[i][1]) - (x1 - pts[i][0]) * (y2 - y1)) / L
        if d > dm:
            dm, im = d, i
    if dm <= tol:
        return [pts[0], pts[-1]]
    return simplify(pts[:im + 1], tol)[:-1] + simplify(pts[im:], tol)


def offset_pts(P, off):
    segs = []
    for (ax, ay), (bx, by) in zip(P, P[1:]):
        L = math.hypot(bx - ax, by - ay) or 1e-9
        nx, ny = -(by - ay) / L, (bx - ax) / L
        segs.append(((ax + nx * off, ay + ny * off), (bx + nx * off, by + ny * off)))
    pts = [segs[0][0]]
    for s1, s2 in zip(segs, segs[1:]):
        (x1, y1), (x2, y2) = s1; (x3, y3), (x4, y4) = s2
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-9:
            pts.append(s1[1]); continue
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        pts.append((x1 + t * (x2 - x1), y1 + t * (y2 - y1)))
    pts.append(segs[-1][1])
    return pts


ROWS_FILE = __import__("os").environ.get("E315_ROWS", "")   # E315: viarows.json; a group that matches a row changes layer through a via row
ROWS_INFO = []
E318 = SHORT   # ramped rows: 45-degree ramps, smaller margins


def row_split(polys, P_, n, pe, w, clr, vd, allpads, skip, valid_fn, lay, other, accepted, target=None):
    """one via row for a laid group: widen the lane pitch to pr around the row, stagger the vias along the track, lanes go on
    `other` after their via. -> (first_parts, second_parts, vias, info) or (None, None, None, why)."""
    R = vd / 2 + w / 2 + clr
    pr = max(pe, R + 0.03)
    f = pr / pe
    vc = vd + clr
    m = max(1, math.ceil(vc / pr - 1e-9))
    dl = math.sqrt(max(vc * vc - pr * pr, 0.0)) if m > 1 or pr < vc else 0.0
    if m > 1 and dl == 0.0:
        dl = 0.1
    tot = [0.0]
    for a_, b_ in zip(P_, P_[1:]):
        tot.append(tot[-1] + math.hypot(b_[0] - a_[0], b_[1] - a_[1]))
    best = None
    for s in range(len(P_) - 1):
        A0, B0 = P_[s], P_[s + 1]
        L0 = math.hypot(B0[0] - A0[0], B0[1] - A0[1])
        if L0 < (0.8 if E318 else 1.5):
            continue
        d0 = ((B0[0] - A0[0]) / L0, (B0[1] - A0[1]) / L0); n0 = (-d0[1], d0[0])
        lat = [(pl[s][0] - A0[0]) * n0[0] + (pl[s][1] - A0[1]) * n0[1] for pl in polys]
        shift = [(f - 1) * l_ for l_ in lat]
        ramp = max(abs(x) for x in shift) / (0.5 if E318 else 0.35) + 0.1
        h = ramp + (m - 1) * dl / 2 + vd / 2 + 0.15
        us = max((pl[s][0] - A0[0]) * d0[0] + (pl[s][1] - A0[1]) * d0[1] for pl in polys)   # common frame: A0 + d0*u + n0*lateral
        ue = min((pl[s + 1][0] - A0[0]) * d0[0] + (pl[s + 1][1] - A0[1]) * d0[1] for pl in polys)
        if ue - us < 2 * h + (0.2 if E318 else 0.8):
            continue
        mg = 0.1 if E318 else 0.4
        lo, hi = us + h + mg, ue - h - mg
        lo_p = max(lo, 1.5 - tot[s] + h)
        hi_p = min(hi, tot[-1] - 1.5 - tot[s] - h)
        if lo_p > hi_p:
            continue
        tg = tot[-1] / 2 if target is None else target * tot[-1]   # E353: target = designer's via row position (fraction of the path)
        uc = min(max((us + ue) / 2 if target is None else tg - tot[s], lo_p), hi_p)
        score = abs(tot[s] + uc - tg)
        if best is None or score < best[0]:
            best = (score, s, d0, n0, shift, ramp, h, uc, lat, A0)
    if best is None:
        return None, None, None, "no_straight"
    _, s, d0, n0, shift, ramp, h, uc, lat, A0 = best
    first, second, vias = [], [], []
    for k, pl in enumerate(polys):
        pt = lambda u, r, k=k: (A0[0] + d0[0] * u + n0[0] * (lat[k] + shift[k] * r), A0[1] + d0[1] * u + n0[1] * (lat[k] + shift[k] * r))
        uv = uc + ((k % m) - (m - 1) / 2) * dl
        v = pt(uv, 1)
        vias.append(v)
        first.append(list(pl[:s + 1]) + [pt(uc - h, 0), pt(uc - h + ramp, 1), v])
        second.append([v, pt(uc + h - ramp, 1), pt(uc + h, 0)] + list(pl[s + 1:]))
    m_ = vd / 2 + clr - 0.03
    for pd in allpads:
        if pd.GetNetCode() in skip:
            continue
        bb = pd.GetBoundingBox()
        l_, r_, t_, b2 = tomm(bb.GetLeft()) - m_, tomm(bb.GetRight()) + m_, tomm(bb.GetTop()) - m_, tomm(bb.GetBottom()) + m_
        if any(l_ < x < r_ and t_ < y < b2 for x, y in vias):
            return None, None, None, "via_pad"
    if not valid_fn(first, lay, skip, w, clr, accepted):
        S_ = [_dense(pl) for pl in first]
        bad = min((cKDTree(S_[a_]).query(S_[b_], k=1)[0].min(), a_, b_) for a_ in range(len(S_)) for b_ in range(a_ + 1, len(S_)))
        DBG.append("rowdbg need %.3f pr %.3f f %.3f m %d dl %.3f bad %s seg %d uc %.2f h %.2f ramp %.2f lat0 %.2f lat1 %.2f" % (w + clr, pr, f, m, dl, bad, s, uc, h, ramp, lat[0], lat[1]))
        return None, None, None, "first_half:" + (DBG[-1] if DBG else "?")
    if not valid_fn(second, other, skip, w, clr, accepted):
        return None, None, None, "second_half:" + (DBG[-1] if DBG else "?")
    frac = (tot[s] + uc) / tot[-1]
    return first, second, vias, dict(seg=s, pr=round(pr, 3), phases=m, step=round(dl, 3), frac=round(frac, 3))


def main():
    src, dst = sys.argv[1], sys.argv[2]
    board = pcbnew.LoadBoard(src)
    bi = ap.parse_board(Path(src))
    bundles = ap.find_bundles(bi, src, ap.ratsnest(bi, max_pads=5000))
    groups = groups_of(bundles)
    ns = board.GetDesignSettings().m_NetSettings
    allpads = list(board.GetPads())
    WMIN[0] = max(tomm(board.GetDesignSettings().m_TrackMinWidth), 0.05)
    xs, ys = [], []
    for g in board.GetDrawings():
        if g.GetLayer() == pcbnew.Edge_Cuts:
            b = g.GetBoundingBox(); xs += [tomm(b.GetLeft()), tomm(b.GetRight())]; ys += [tomm(b.GetTop()), tomm(b.GetBottom())]
    X0, Y0 = min(xs), min(ys)
    _bx = __import__("os").environ.get("E356_BOX", "")   # E356 SL: grid only inside this window (x0,y0,x1,y1), clamped to the board box
    if _bx:
        _b = [float(v) for v in _bx.split(",")]
        xs = [max(_b[0], min(xs)), min(_b[2], max(xs))]; ys = [max(_b[1], min(ys)), min(_b[3], max(ys))]
        X0, Y0 = min(xs), min(ys)
    W, H = int((max(xs) - X0) / G) + 1, int((max(ys) - Y0) / G) + 1
    ridx = lambda x, y: (int(round((y - Y0) / G)), int(round((x - X0) / G)))

    def pad_at(x, y):
        best = None
        for p in allpads:
            q = p.GetPosition()
            d = math.hypot(tomm(q.x) - x, tomm(q.y) - y)
            if d < 0.3 and p.GetNetCode() != 0 and (best is None or d < best[0]):
                best = (d, p)
        return best[1] if best else None

    def pad_mask(layer, skip, clr):
        m = np.zeros((H, W), bool)
        if EXACT and E343:   # E343: search blocks cells within clr (+0.03 slack) of the TRUE pad polygon, as the check does
            r_ = clr + 0.03
            for p in allpads:
                if not p.IsOnLayer(layer) or p.GetNetCode() in skip:
                    continue
                b = p.GetBoundingBox()
                i0, j0 = ridx(tomm(b.GetLeft()) - r_ - G, tomm(b.GetTop()) - r_ - G); i1, j1 = ridx(tomm(b.GetRight()) + r_ + G, tomm(b.GetBottom()) + r_ + G)
                i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, H - 1), min(j1, W - 1)
                if i1 < i0 or j1 < j0:
                    continue
                ii, jj = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
                pts = np.stack([X0 + jj.ravel() * G, Y0 + ii.ravel() * G], 1)
                d = _poly_dist(_padpoly(p, layer), pts).reshape(ii.shape)
                m[i0:i1 + 1, j0:j1 + 1] |= d < r_
            return m
        if EXACT:
            clr = 0.0
        for p in allpads:
            if not p.IsOnLayer(layer) or p.GetNetCode() in skip:
                continue
            b = p.GetBoundingBox()
            i0, j0 = ridx(tomm(b.GetLeft()) - clr, tomm(b.GetTop()) - clr); i1, j1 = ridx(tomm(b.GetRight()) + clr, tomm(b.GetBottom()) + clr)
            if EXACT:   # cells whose centre lies inside the pad box
                i0, j0 = int(math.ceil((tomm(b.GetTop()) - Y0) / G)), int(math.ceil((tomm(b.GetLeft()) - X0) / G))
                i1, j1 = int(math.floor((tomm(b.GetBottom()) - Y0) / G)), int(math.floor((tomm(b.GetRight()) - X0) / G))
            m[max(i0, 0):max(i1 + 1, 0), max(j0, 0):max(j1 + 1, 0)] = True
        return m

    _PD = {}
    _FOOT = {}
    _PB = {}
    _DM = {}

    def _pad_blocks(layer, hs, m, wbox=None):
        """E350: per pad on the layer: (net, first coarse row, first coarse col, 4 blocked maps by orientation). A ribbon centreline cell
        is blocked when the segment of half length hs through it (perpendicular to DIRS[o]) comes within m of the pad's true polygon
        (the test valid() makes); evaluated on a grid of G/5."""
        key = (layer, round(hs, 3), round(m, 3))   # E353: per-pad cache across windows (the pad map was rebuilt for every bundle window)
        cache = _PB.setdefault(key, {})
        f_ = G / 5.0
        R = hs + m
        Rb = math.ceil(R / 1.5) * 1.5   # step 3: distance map covers a bucket of R, shared by bundle sizes in it
        out = []
        for pi, p in enumerate(allpads):
            if not p.IsOnLayer(layer):
                continue
            bb = p.GetBoundingBox()
            if wbox is not None and (tomm(bb.GetRight()) + R < wbox[0] or tomm(bb.GetLeft()) - R > wbox[1] or tomm(bb.GetBottom()) + R < wbox[2] or tomm(bb.GetTop()) - R > wbox[3]):
                continue
            if pi in cache:
                if cache[pi] is not None:
                    out.append(cache[pi])
                continue
            dk_ = (layer, round(m, 3), pi, Rb)
            if dk_ in _DM:   # step 3: the distance map does not depend on hs: built once per pad, only the footprint dilation is per bundle size
                if _DM[dk_] is None:
                    cache[pi] = None
                    continue
                fy0, fx0, Dm = _DM[dk_]
            else:
                fy0 = fx0 = None
            if fx0 is not None:
                oy, ox = (-fy0) % 5, (-fx0) % 5
                bls = []
                if hs <= 0:
                    bls = [Dm[oy::5, ox::5]] * 4
                else:
                    for o in range(4):
                        fk = (o, round(hs, 3))
                        if fk not in _FOOT:
                            dx, dy = DIRS[o]; nr = math.hypot(dx, dy); px, py = -dy / nr, dx / nr
                            K = int(math.ceil(hs / f_)) + 1
                            ft = np.zeros((2 * K + 1, 2 * K + 1), bool)
                            for t in np.arange(-hs, hs + 1e-9, f_ / 2):
                                ft[K + int(round(t * py / f_)), K + int(round(t * px / f_))] = True
                            _FOOT[fk] = ft
                        bls.append(_line_dil(Dm, _FOOT[fk], fk)[oy::5, ox::5])
                cache[pi] = (p.GetNetCode(), (fy0 + oy) // 5, (fx0 + ox) // 5, bls)
                out.append(cache[pi])
                continue
            fx0 = max(int(math.floor((tomm(bb.GetLeft()) - Rb - X0) / f_)), 0); fx1 = min(int(math.ceil((tomm(bb.GetRight()) + Rb - X0) / f_)), (W - 1) * 5)
            fy0 = max(int(math.floor((tomm(bb.GetTop()) - Rb - Y0) / f_)), 0); fy1 = min(int(math.ceil((tomm(bb.GetBottom()) + Rb - Y0) / f_)), (H - 1) * 5)
            if fx1 < fx0 or fy1 < fy0:
                cache[pi] = None
                _DM[(layer, round(m, 3), pi, Rb)] = None
                continue
            ii, jj = np.meshgrid(np.arange(fy0, fy1 + 1), np.arange(fx0, fx1 + 1), indexing="ij")
            pts = np.stack([X0 + jj.ravel() * f_, Y0 + ii.ravel() * f_], 1)
            Dm = (_poly_dist(_padpoly(p, layer), pts).reshape(ii.shape) < m)
            _DM[(layer, round(m, 3), pi, Rb)] = (fy0, fx0, Dm)
            oy, ox = (-fy0) % 5, (-fx0) % 5
            bls = []
            if hs <= 0:
                one = Dm[oy::5, ox::5]
                bls = [one] * 4
            else:
                for o in range(4):
                    fk = (o, round(hs, 3))
                    if fk not in _FOOT:
                        dx, dy = DIRS[o]; nr = math.hypot(dx, dy); px, py = -dy / nr, dx / nr
                        K = int(math.ceil(hs / f_)) + 1
                        ft = np.zeros((2 * K + 1, 2 * K + 1), bool)
                        for t in np.arange(-hs, hs + 1e-9, f_ / 2):
                            ft[K + int(round(t * py / f_)), K + int(round(t * px / f_))] = True
                        _FOOT[fk] = ft
                    bls.append(_line_dil(Dm, _FOOT[fk], fk)[oy::5, ox::5])
            cache[pi] = (p.GetNetCode(), (fy0 + oy) // 5, (fx0 + ox) // 5, bls)
            out.append(cache[pi])
        return out

    def pad_free(layer, skip, hs, m, win=None):
        """4 bool maps (free = not blocked by a foreign pad) over the board or over win = (i0, i1, j0, j1)."""
        i0, i1, j0, j1 = win if win else (0, H, 0, W)
        F = [np.ones((i1 - i0, j1 - j0), bool) for _ in range(4)]
        wbox = (X0 + j0 * G, X0 + j1 * G, Y0 + i0 * G, Y0 + i1 * G) if (win and hs > 0 and __import__('os').environ.get('E352_WBOX', '1') == '1') else None
        if wbox is not None:
            wbox = tuple(round(v, 1) for v in wbox)
        for nc_, ci0, cj0, bls in _pad_blocks(layer, hs, m, wbox):
            if nc_ in skip:
                continue
            h_, w_ = bls[0].shape
            a0, a1, b0, b1 = max(ci0, i0), min(ci0 + h_, i1), max(cj0, j0), min(cj0 + w_, j1)
            if a1 <= a0 or b1 <= b0:
                continue
            for o in range(4):
                F[o][a0 - i0:a1 - i0, b0 - j0:b1 - j0] &= ~bls[o][a0 - ci0:a1 - ci0, b0 - cj0:b1 - cj0]
        return F

    def mk_free(layer, skip, w, clr, n_, pe_, rest, Wr_):
        """E350: free maps per direction = exact pad test & the old dilation of the rest (edge, laid copper)."""
        PF = pad_free(layer, skip, (n_ - 1) * pe_ / 2, w / 2 + clr - 0.03)
        return [PF[d % 4] & ~binary_dilation(rest, structure=line_elem(d, Wr_)) for d in range(8)]
    edge = np.zeros((H, W), bool)
    _em = 2 if EXACT else 6
    edge[:_em, :] = edge[-_em:, :] = True; edge[:, :_em] = edge[:, -_em:] = True
    laid_masks = {pcbnew.F_Cu: np.zeros((H, W), bool), pcbnew.B_Cu: np.zeros((H, W), bool)}
    order = sorted(groups, key=lambda g: -sum(bundles[i]["wires"] for i in g))
    _E = __import__("os").environ
    FLIP_G = None
    if _E.get("E335_FLIP", "") != "":   # E335: the k-th largest group tries the other layer first
        _k = int(_E["E335_FLIP"]); FLIP_G = order[_k] if _k < len(order) else None
    if _E.get("E335_SEED", "") != "":   # E335: shuffled group order
        import random as _r
        order = list(order); _r.Random(int(_E["E335_SEED"])).shuffle(order)
    V365 = _E.get("E365_VAR", "")   # E365: seed -> random group subset (50-100% get trunks), order, layer-first per group
    DROP365, FLIPS365 = set(), set()
    if V365 != "":
        import random as _r5
        _rg = _r5.Random(int(V365)); _fr = _rg.uniform(0.5, 1.0)
        order = list(order); _rg.shuffle(order)
        _nk = max(1, round(_fr * len(order)))
        DROP365 = {id(x) for x in order[_nk:]}
        FLIPS365 = {id(x) for x in order if _rg.random() < 0.5}
    lanes_out, groups_out = [], []
    accepted = {}

    def valid(polys, layer, skip, w, clr, acc):
        """exact check of the lane copper: lane to lane, to lanes laid before and to other nets' pads on the layer."""
        S = [_dense(pl) for pl in polys]
        need = w + clr - 0.03
        for a_ in range(len(S)):
            for b_ in range(a_ + 1, len(S)):
                if cKDTree(S[a_]).query(S[b_], k=1)[0].min() < need:
                    DBG.append('lane-lane'); _stop('lane'); return False
        for other in acc.get(layer, []):
            tr = cKDTree(_dense(other))
            if any(tr.query(sp, k=1)[0].min() < need for sp in S):
                DBG.append('acc'); _stop('acc'); return False
        allp = np.vstack(S)
        m_ = w / 2 + clr - 0.03
        if SHORT and len(CUR_OWN) == len(S) and len(S) > 1:
            for pd in allpads:
                if not pd.IsOnLayer(layer):
                    continue
                bb = pd.GetBoundingBox()
                l_, r_, t_, b2 = tomm(bb.GetLeft()) - m_, tomm(bb.GetRight()) + m_, tomm(bb.GetTop()) - m_, tomm(bb.GetBottom()) + m_
                for k_, Sk in enumerate(S):
                    if pd.GetNetCode() == CUR_OWN[k_]:
                        continue
                    if ((Sk[:, 0] > l_) & (Sk[:, 0] < r_) & (Sk[:, 1] > t_) & (Sk[:, 1] < b2)).any():
                        if E343 or E340_LOG:
                            q_ = Sk[(Sk[:, 0] > l_) & (Sk[:, 0] < r_) & (Sk[:, 1] > t_) & (Sk[:, 1] < b2)]
                            c_ = _cause(pd, layer, q_, w, clr, WMIN[0])
                            if E343 and c_ == "shape":
                                continue
                            if E340_LOG and not DIRECT[0]:
                                CAUSES.append(c_)
                        DBG.append('pad2 ' + pd.GetParentFootprint().GetReference() + pd.GetNumber()); _stop('pad', Sk, (l_, r_, t_, b2)); return False
            return True
        for pd in allpads:
            if not pd.IsOnLayer(layer) or pd.GetNetCode() in skip:
                continue
            bb = pd.GetBoundingBox()
            l_, r_, t_, b2 = tomm(bb.GetLeft()) - m_, tomm(bb.GetRight()) + m_, tomm(bb.GetTop()) - m_, tomm(bb.GetBottom()) + m_
            if ((allp[:, 0] > l_) & (allp[:, 0] < r_) & (allp[:, 1] > t_) & (allp[:, 1] < b2)).any():
                if E343 or E340_LOG:
                    q_ = allp[(allp[:, 0] > l_) & (allp[:, 0] < r_) & (allp[:, 1] > t_) & (allp[:, 1] < b2)]
                    c_ = _cause(pd, layer, q_, w, clr, WMIN[0])
                    if E343 and c_ == "shape":
                        continue
                    if E340_LOG and not DIRECT[0]:
                        CAUSES.append(c_)
                DBG.append('pad ' + pd.GetParentFootprint().GetReference() + pd.GetNumber()); _stop('pad', allp, (l_, r_, t_, b2)); return False
        return True
    def edge_ok(pl):
        D_ = _dense(pl)
        for x, y in D_:
            if min(math.hypot(x - pl[0][0], y - pl[0][1]), math.hypot(x - pl[-1][0], y - pl[-1][1])) < 1.5:
                continue
            i, j = ridx(x, y)
            if not (0 <= i < H and 0 <= j < W) or edge[i, j]:
                return False
        return True
    new = []
    ORA = _E.get("E337_ORACLE", "")   # E337: "" = default | O = designer corridor + layers + via cut | L = designer layers + via cut only
    DT = {}
    if _E.get("E369_INPUT", "") == "1":   # E369: input board only, no designer copper
        if ORA or _E.get("E338_REPLAY", "") or _E.get("E337_DES", ""):
            raise RuntimeError("E369_INPUT with a designer-board setting")
    elif ORA or _E.get("E338_REPLAY", "") or E340_ARM:
        db_ = pcbnew.LoadBoard(_E["E337_DES"])
        for t_ in db_.GetTracks():
            nm_ = t_.GetNetname()
            ent_ = DT.setdefault(nm_, dict(seg=[], via=[]))
            if t_.Type() == pcbnew.PCB_VIA_T:
                ent_["via"].append((tomm(t_.GetPosition().x), tomm(t_.GetPosition().y)))
            else:
                ent_["seg"].append((tomm(t_.GetStart().x), tomm(t_.GetStart().y), tomm(t_.GetEnd().x), tomm(t_.GetEnd().y), t_.GetLayer()))
    _gorder = list(order)
    _pre = _E.get("E356_PRE", "")   # E356 SL: copper laid by the coarse pass is replayed as obstacles + tracks
    if _pre:
        for ent in json.load(open(_pre)):
            wq, cq = ent["w"], ent["clr"]
            parts_ = [(ent["pts"], pcbnew.F_Cu if ent["layer"] == "F.Cu" else pcbnew.B_Cu)]
            if "via" in ent:
                parts_.append((ent["pts2"], pcbnew.F_Cu if ent["layer2"] == "F.Cu" else pcbnew.B_Cu))
            nc_ = board.FindNet(ent["net"]).GetNetCode()
            for pts_, ly_ in parts_:
                rr = int(math.ceil((wq / 2 + cq) / G)) + 1
                for (x1, y1), (x2, y2) in zip(pts_, pts_[1:]):
                    nn = max(1, int(math.hypot(x2 - x1, y2 - y1) / (G / 2)))
                    for q in range(nn + 1):
                        i_, j_ = ridx(x1 + (x2 - x1) * q / nn, y1 + (y2 - y1) * q / nn)
                        if -rr <= i_ < H + rr and -rr <= j_ < W + rr:
                            laid_masks[ly_][max(i_ - rr, 0):max(i_ + rr + 1, 0), max(j_ - rr, 0):max(j_ + rr + 1, 0)] = True
                    if math.hypot(x2 - x1, y2 - y1) >= 1e-4:
                        t = pcbnew.PCB_TRACK(board)
                        t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
                        t.SetWidth(mm(wq)); t.SetLayer(ly_); t.SetNetCode(nc_)
                        board.Add(t)
                accepted.setdefault(ly_, []).append(pts_)
            if "via" in ent:
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(mm(ent["via"][0]), mm(ent["via"][1]))); v.SetWidth(mm(ent["vd"])); v.SetDrill(mm(ent["vdrill"]))
                v.SetNetCode(nc_); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                board.Add(v)
            lanes_out.append(ent)
    _only_g = _E.get("E356_GROUP", "")
    _CAP = float(_E.get("E359_LAYCAP", "240")); _STALL = float(_E.get("E359_STALL", "300"))
    _prog = [time.time() - T0]; _prev = [0]; _gt0 = [time.time() - T0]; _tm = dict(grid_build_s=round(time.time() - T0, 1), groups=[])
    def _stamp():
        now = time.time() - T0
        for r_ in groups_out[_prev[0]:]:
            _tm["groups"].append(dict(secs=round(now - _gt0[0], 1), laid=bool(r_.get("laid")), why=r_.get("why")))
            if r_.get("laid"): _prog[0] = now
        _prev[0] = len(groups_out); _gt0[0] = now
    for g in order:
        _stamp()
        _gi = _gorder.index(g)
        if _only_g != "" and int(_only_g) != _gi:
            groups_out.append(dict(laid=False, why="skip")); continue
        _only = _E.get("E336_ONLY", "")
        _on = _only == "" or int(_only) == _gi
        EXT = _E.get("E336_EXT", "trunk") if _on else "trunk"      # E336: trunk | block | pins
        SPLIT = (_E.get("E336_SPLIT", "") == "1") if _on else False   # E336: whole-bundle layer change at the block
        if id(g) in DROP365:
            groups_out.append(dict(laid=False, why="skip")); continue
        LAYS = (pcbnew.B_Cu, pcbnew.F_Cu) if (FLIP_G is not None and g is FLIP_G) else (pcbnew.F_Cu, pcbnew.B_Cu)
        if id(g) in FLIPS365: LAYS = (pcbnew.B_Cu, pcbnew.F_Cu)
        print('group start %.1f s' % (time.time() - T0), file=sys.stderr, flush=True)
        _d0 = (len(SWL), len(DBG), len(STOPS))
        bs = [bundles[i] for i in g]
        wires = []   # (near_end, far_end)
        cnt = {}
        for b in bs:
            cnt[b["a"]] = cnt.get(b["a"], 0) + 1; cnt[b["b"]] = cnt.get(b["b"], 0) + 1
        S = max(cnt, key=lambda k: cnt[k])
        for b in bs:
            na, fa = (b["ends_a"], b["ends_b"]) if b["a"] == S else (b["ends_b"], b["ends_a"])
            wires += list(zip(na, fa))
        seen, uw = set(), []
        for ne, fe in wires:
            p, q = pad_at(*ne), pad_at(*fe)
            if p is None or q is None or p.GetNetCode() != q.GetNetCode():
                continue
            key_ = (p.GetNetCode(), id(p), id(q)) if E346P else p.GetNetCode()
            if key_ in seen or (E346P and (p.GetNetCode(), id(q), id(p)) in seen):
                continue
            seen.add(key_); uw.append((ne, fe, p, q))
        n = len(uw)
        _ee = [q for u in uw for q in (u[0], u[1])]
        rec = dict(wires=n, bundles=len(g), part=S, ends=[min(q[0] for q in _ee), min(q[1] for q in _ee), max(q[0] for q in _ee), max(q[1] for q in _ee)], uw_nets=[u[2].GetNetname() for u in uw])   # E346: nets that got past the pad / dedupe filter
        if n < (1 if E346P else 2):
            rec.update(laid=False, why="few"); groups_out.append(rec); continue
        nc = ns.GetEffectiveNetClass(uw[0][2].GetNetname())
        w = tomm(nc.GetTrackWidth()) if nc else 0.25
        clr = tomm(nc.GetClearance()) if nc else 0.2
        pe = w + clr + 0.05
        Wr = (n - 1) * pe + w + 2 * clr
        PW = Wr - 2 * clr if EXACT else Wr + 2 * clr
        if _E.get("E338_REPLAY", ""):   # E338 part A: replay the designer's copper of this group's nets through the lay's blocking map
            from router.fr_keepout import e338_replay as _rp
            rec.update(replay=_rp.replay(dict(uw=uw, DT=DT, pad_mask=pad_mask, edge=edge, line_elem=line_elem, ridx=ridx, H=H, W=W, w=w,
                                              clr=clr, G=G, allpads=allpads, tomm=tomm, F_Cu=pcbnew.F_Cu, B_Cu=pcbnew.B_Cu, X0=X0, Y0=Y0)))
            groups_out.append(rec); continue
        near = [u[0] for u in uw]; far = [u[1] for u in uw]
        cn, cf = centroid(near), centroid(far)
        D = math.hypot(cf[0] - cn[0], cf[1] - cn[1])
        direct = False
        if D < 1e-6:
            if not SHORT:
                rec.update(laid=False, why="run_short"); groups_out.append(rec); continue
            direct = True; ux = uy = 0.0
        ux, uy = (cf[0] - cn[0]) / D, (cf[1] - cn[1]) / D

        def box(parts):
            ps = [p for p in allpads if p.GetParentFootprint().GetReference() in parts]
            return [tomm(p.GetPosition().x) for p in ps], [tomm(p.GetPosition().y) for p in ps]
        fparts = {pad_at(*e).GetParentFootprint().GetReference() for e in far}
        GRP[0] = np.array([[tomm(p_.GetPosition().x), tomm(p_.GetPosition().y)] for p_ in allpads if p_.GetParentFootprint().GetReference() in ({S} | fparts)])
        sx_, sy_ = box({S})
        t_s = 0.0
        while t_s < D and min(sx_) - 0.5 <= cn[0] + ux * t_s <= max(sx_) + 0.5 and min(sy_) - 0.5 <= cn[1] + uy * t_s <= max(sy_) + 0.5:
            t_s += 0.25
        t_s += {"trunk": 1.5, "block": 0.5, "pins": 0.0}[EXT]
        if EXT == "pins":
            t_s = 0.0
        fx_, fy_ = box(fparts)
        t_e = D
        while t_e > t_s and min(fx_) - 0.5 <= cn[0] + ux * t_e <= max(fx_) + 0.5 and min(fy_) - 0.5 <= cn[1] + uy * t_e <= max(fy_) + 0.5:
            t_e -= 0.25
        t_e -= {"trunk": 1.5, "block": 0.5, "pins": 0.0}[EXT]
        if EXT == "pins":
            t_e = D
        rec.update(run_mm=round(t_e - t_s, 1), width_mm=round(Wr, 2), parts=sorted({S} | fparts))
        if t_e - t_s < MIN_RUN:
            if not SHORT:
                rec.update(laid=False, why="run_short"); groups_out.append(rec); continue
            direct = not (E346P and E340_ARM)
        skip = {u[2].GetNetCode() for u in uw}
        path = lay = None
        DIRECT[0] = direct
        if direct:
            CUR_OWN[:] = []
            dpa = [[tuple(u[0]), tuple(u[1])] for u in uw]
            if False:
                pass
            else:   # the whole group does not fit on one layer: wire by wire, first layer that fits
                plan = []
                acc2 = {k_: list(v_) for k_, v_ in accepted.items()}
                for k in range(len(uw)):
                    a_, b_ = dpa[k][0], dpa[k][-1]
                    mx, my = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2
                    ln = math.hypot(b_[0] - a_[0], b_[1] - a_[1]) or 1e-9
                    nx_, ny_ = -(b_[1] - a_[1]) / ln, (b_[0] - a_[0]) / ln
                    cands = [[a_, b_], [a_, (a_[0], b_[1]), b_], [a_, (b_[0], a_[1]), b_]]
                    for off in (0.8, 1.6, 2.4, 3.2, 4.8):
                        for sg in (1, -1):
                            cands.append([a_, (mx + sg * off * nx_, my + sg * off * ny_), b_])
                    if E375S:   # E375: S-shape with 45-degree ramps through the gap between pads of the part in the way (lane shifted half a pitch)
                        ux2, uy2 = (b_[0] - a_[0]) / ln, (b_[1] - a_[1]) / ln
                        for off in (1.27, 2.54, 0.8, 1.6, 3.81, 5.08):
                            for sg in (1, -1):
                                r2 = off
                                if ln <= 2 * r2 + 0.2:
                                    continue
                                sx2, sy2 = sg * off * nx_, sg * off * ny_
                                cands.append([a_, (a_[0] + r2 * ux2 + sx2, a_[1] + r2 * uy2 + sy2), (b_[0] - r2 * ux2 + sx2, b_[1] - r2 * uy2 + sy2), b_])
                    done_ = False
                    for cand in cands:
                        for layer in LAYS:
                            if valid([cand], layer, {uw[k][2].GetNetCode()}, w, clr, acc2) and edge_ok(cand):
                                dpa[k] = cand; plan.append((k, layer)); acc2.setdefault(layer, []).append(cand); done_ = True; break
                        if done_:
                            break
                if not plan:
                    if E460_LOG:
                        rec.update(r460=dict(dbg=dict(_c460(DBG[_d0[1]:])), stops=STOPS[_d0[2]:][:6]))
                    rec.update(laid=False, why="short_blocked"); groups_out.append(rec); continue
            for k, layer in plan:
                accepted.setdefault(layer, []).append(dpa[k])
            lay = plan[0][1]
            dp = [dpa[k] for k, _ in plan]
            for (k, ly) in plan:
                ne, fe, p, q = uw[k]
                pts = dpa[k]
                lanes_out.append(dict(net=p.GetNetname(), near=p.GetParentFootprint().GetReference() + "-" + p.GetNumber(),
                    far=q.GetParentFootprint().GetReference() + "-" + q.GetNumber(), w=w, clr=clr,
                    layer="F.Cu" if ly == pcbnew.F_Cu else "B.Cu", pts=[[round(x, 3), round(y, 3)] for x, y in pts], group=len(groups_out)))
                for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                    t = pcbnew.PCB_TRACK(board)
                    t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
                    t.SetWidth(mm(w)); t.SetLayer(ly); t.SetNetCode(p.GetNetCode()); board.Add(t)
                    n_ = max(2, int(math.hypot(x2 - x1, y2 - y1) / G))
                    for q_ in range(n_ + 1):
                        ii, jj = ridx(x1 + (x2 - x1) * q_ / n_, y1 + (y2 - y1) * q_ / n_)
                        paint(laid_masks[ly], ii, jj, 0, w + 2 * clr)
            rec.update(laid=True, layer="F" if lay == pcbnew.F_Cu else "B", direct=True, laid_wires=len(plan),
                       length_mm=round(sum(math.hypot(b2_[0] - a2_[0], b2_[1] - a2_[1]) for d_ in dp for a2_, b2_ in zip(d_, d_[1:])), 1))
            groups_out.append(rec); continue
        if _E.get("E338_LAY", "") == "W" or E340_ARM:   # E338: wire by wire, each wire follows its neighbour
            from types import SimpleNamespace as _NS
            from router.fr_keepout import wire_lay as _wl
            if time.time() - T0 > _CAP or (_CAP != 240 and time.time() - T0 - _prog[0] > _STALL):
                rec.update(laid=False, why="time"); groups_out.append(rec); continue
            vd = tomm(nc.GetViaDiameter()) if nc else 0.6
            vdrill = tomm(nc.GetViaDrill()) if nc else 0.3
            cm_w, tries_w = None, []
            if ORA:
                nets_ = [u[2].GetNetname() for u in uw]
                sg = [x for nn_ in nets_ for x in DT.get(nn_, {}).get("seg", []) if x[4] in (pcbnew.F_Cu, pcbnew.B_Cu)]
                vs = [v_ for nn_ in nets_ for v_ in DT.get(nn_, {}).get("via", [])]
                if not sg:
                    rec.update(laid=False, why="ora_nocopper"); groups_out.append(rec); continue
                corr = np.zeros((H, W), bool)
                lenl = {pcbnew.F_Cu: 0.0, pcbnew.B_Cu: 0.0}
                for x1, y1, x2, y2, l_ in sg:
                    lenl[l_] += math.hypot(x2 - x1, y2 - y1)
                    m_ = max(2, int(math.hypot(x2 - x1, y2 - y1) / (G / 2)))
                    for q_ in range(m_ + 1):
                        ii, jj = ridx(x1 + (x2 - x1) * q_ / m_, y1 + (y2 - y1) * q_ / m_)
                        if 0 <= ii < H and 0 <= jj < W:
                            corr[ii, jj] = True
                cm_w = binary_dilation(corr, iterations=2) if ORA == "O" else None
                dom = max(lenl, key=lenl.get)
                if len(vs) >= 2:
                    cutv = sorted((v_[0] - cn[0]) * ux + (v_[1] - cn[1]) * uy for v_ in vs)[len(vs) // 2]
                    before = {pcbnew.F_Cu: 0.0, pcbnew.B_Cu: 0.0}
                    for x1, y1, x2, y2, l_ in sg:
                        if ((x1 + x2) / 2 - cn[0]) * ux + ((y1 + y2) / 2 - cn[1]) * uy < cutv:
                            before[l_] += math.hypot(x2 - x1, y2 - y1)
                    tries_w.append(("split", max(before, key=before.get), cutv))
                tries_w.append(("single", dom, None))
                tries_w.append(("single", pcbnew.B_Cu if dom == pcbnew.F_Cu else pcbnew.F_Cu, None))
            else:
                tries_w = [("single", L_, None) for L_ in LAYS]
                for L_ in LAYS:
                    for fr_ in (0.5, 0.35):
                        tries_w.append(("split", L_, t_s + fr_ * (t_e - t_s)))
            wp = pe
            CW = _NS(G=G, w=w, clr=clr, pe=wp, vd=vd, ux=ux, uy=uy, cn=cn, t_s=t_s, t_e=t_e, uw=uw, H=H, W=W, X0=X0, Y0=Y0,
                     ridx=ridx, allpads=allpads, tomm=tomm, DBG=DBG, F_Cu=pcbnew.F_Cu, B_Cu=pcbnew.B_Cu, pad_mask=pad_mask,
                     edge=edge, laid_masks=laid_masks, line_elem=line_elem, pad_free=pad_free, E350=E350, cm=cm_w, search=search, simplify=simplify,
                     offset_pts=offset_pts, valid=valid, accepted=accepted, CUR_OWN=CUR_OWN, dense=_dense, tries=tries_w,
                     deadline=T0 + _CAP + 30)
            if E340_ARM:
                from router.fr_keepout import e340_replay_lay as _e340
                if __import__("os").environ.get("E368_PICK") == "1":
                    from router.fr_keepout import e368_pick as _e368
                    res = _e368.lay_group_pick(CW, DT, E340_ARM)
                    rec["e368"] = res.get("e368")
                else:
                    res = _e340.lay_group(CW, DT, E340_ARM)
            else:
                res = _wl.lay_group(CW)
            rec["net_fail"] = res.get("net_fail")   # E346
            if res.get("e360") is not None:
                rec["e360"] = res["e360"]   # E360: legs laid, own-bundle blocks, retries
            if not res["wires"]:
                rec.update(laid=False, why="w_none", w_fails=res["allfails"]); groups_out.append(rec); continue
            hq = int(math.ceil((w / 2 + (0 if EXACT else clr)) / G))
            for wd_ in res["wires"]:
                ne, fe, p, q = res["uw"][wd_["k"]]
                segs_ = [(wd_["pts"], wd_["layer"])]
                ent = dict(net=p.GetNetname(), near=p.GetParentFootprint().GetReference() + "-" + p.GetNumber(),
                           far=q.GetParentFootprint().GetReference() + "-" + q.GetNumber(), w=w, clr=clr,
                           layer="F.Cu" if wd_["layer"] == pcbnew.F_Cu else "B.Cu",
                           pts=[[round(x, 3), round(y, 3)] for x, y in wd_["pts"]], group=len(groups_out))
                accepted.setdefault(wd_["layer"], []).append(wd_["pts"])
                if wd_["pts2"] is not None:
                    v_ = wd_["via"]
                    ent.update(layer2="F.Cu" if wd_["layer2"] == pcbnew.F_Cu else "B.Cu",
                               pts2=[[round(x, 3), round(y, 3)] for x, y in wd_["pts2"]],
                               via=[round(v_[0], 3), round(v_[1], 3)], vd=vd, vdrill=vdrill)
                    segs_.append((wd_["pts2"], wd_["layer2"]))
                    accepted.setdefault(wd_["layer2"], []).append(wd_["pts2"])
                    via_ = pcbnew.PCB_VIA(board)
                    via_.SetPosition(pcbnew.VECTOR2I(mm(v_[0]), mm(v_[1]))); via_.SetWidth(mm(vd)); via_.SetDrill(mm(vdrill))
                    via_.SetNetCode(p.GetNetCode()); via_.SetViaType(pcbnew.VIATYPE_THROUGH); via_.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                    board.Add(via_)
                for mp_, ml_, mv_ in wd_.get("more", []):
                    accepted.setdefault(ml_, []).append(mp_)
                    segs_.append((mp_, ml_))
                    via_ = pcbnew.PCB_VIA(board)
                    via_.SetPosition(pcbnew.VECTOR2I(mm(mv_[0]), mm(mv_[1]))); via_.SetWidth(mm(vd)); via_.SetDrill(mm(vdrill))
                    via_.SetNetCode(p.GetNetCode()); via_.SetViaType(pcbnew.VIATYPE_THROUGH); via_.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                    board.Add(via_)
                lanes_out.append(ent)
                for sp_, sl_ in segs_:
                    for (x1, y1), (x2, y2) in zip(sp_, sp_[1:]):
                        if math.hypot(x2 - x1, y2 - y1) < 1e-4:
                            continue
                        t = pcbnew.PCB_TRACK(board)
                        t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
                        t.SetWidth(mm(w)); t.SetLayer(sl_); t.SetNetCode(p.GetNetCode()); board.Add(t)
                        for q_ in range(max(2, int(math.hypot(x2 - x1, y2 - y1) / (G / 2))) + 1):
                            m2 = max(2, int(math.hypot(x2 - x1, y2 - y1) / (G / 2)))
                            ii, jj = ridx(x1 + (x2 - x1) * q_ / m2, y1 + (y2 - y1) * q_ / m2)
                            laid_masks[sl_][max(ii - hq, 0):ii + hq + 1, max(jj - hq, 0):jj + hq + 1] = True
            rec.update(laid=True, layer=res["kind"], w_planned=len(res["wires"]), w_fol_mm=round(res["fol_mm"], 1),
                       w_tot_mm=round(res["tot_mm"], 1), w_fails=res["allfails"], w_vias=sum(1 for x in res["wires"] if x["pts2"] is not None))
            groups_out.append(rec)
            continue
        split_res = None
        if ORA:
            nets_ =[u[2].GetNetname() for u in uw]
            sg = [x for nn_ in nets_ for x in DT.get(nn_, {}).get("seg", []) if x[4] in (pcbnew.F_Cu, pcbnew.B_Cu)]
            vs = [v_ for nn_ in nets_ for v_ in DT.get(nn_, {}).get("via", [])]
            corr = np.zeros((H, W), bool)
            for x1, y1, x2, y2, _l in sg:
                m_ = max(2, int(math.hypot(x2 - x1, y2 - y1) / (G / 2)))
                for q_ in range(m_ + 1):
                    ii, jj = ridx(x1 + (x2 - x1) * q_ / m_, y1 + (y2 - y1) * q_ / m_)
                    if 0 <= ii < H and 0 <= jj < W:
                        corr[ii, jj] = True
            corr = binary_dilation(corr, iterations=2)
            lenl = {pcbnew.F_Cu: 0.0, pcbnew.B_Cu: 0.0}
            for x1, y1, x2, y2, l_ in sg:
                lenl[l_] += math.hypot(x2 - x1, y2 - y1)
            rec.update(ora_seg=len(sg), ora_vias=len(vs))
            if not sg:
                rec.update(laid=False, why="ora_nocopper"); groups_out.append(rec); continue
            cm = corr if ORA == "O" else None
            dom = max(lenl, key=lenl.get)
            vd = tomm(nc.GetViaDiameter()) if nc else 0.6
            tries = []
            if len(vs) >= 2:   # designer changes layer: cut = median via position along the run; first layer = designer's layer before it
                cutv = sorted((v_[0] - cn[0]) * ux + (v_[1] - cn[1]) * uy for v_ in vs)[len(vs) // 2]
                before = {pcbnew.F_Cu: 0.0, pcbnew.B_Cu: 0.0}
                for x1, y1, x2, y2, l_ in sg:
                    if ((x1 + x2) / 2 - cn[0]) * ux + ((y1 + y2) / 2 - cn[1]) * uy < cutv:
                        before[l_] += math.hypot(x2 - x1, y2 - y1)
                tries.append(("split", max(before, key=before.get), cutv))
            tries.append(("single", dom, None))
            tries.append(("single", pcbnew.B_Cu if dom == pcbnew.F_Cu else pcbnew.F_Cu, None))
            for kind, lay0, cutv in tries:
                if path or split_res:
                    break
                oth0 = pcbnew.B_Cu if lay0 == pcbnew.F_Cu else pcbnew.F_Cu
                oA = pad_mask(lay0, skip, clr) | edge | laid_masks[lay0]
                if kind == "split":
                    oB = pad_mask(oth0, skip, clr) | edge | laid_masks[oth0]
                    ii_, jj_ = np.mgrid[0:H, 0:W]
                    proj = ((X0 + jj_ * G - cn[0]) * ux + (Y0 + ii_ * G - cn[1]) * uy)
                    obst = np.where(proj < cutv, oA, oB)
                else:
                    obst = oA
                free_ = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]
                if cm is not None:
                    free_ = [np.logical_and(f_, cm) for f_ in free_]
                lab_ = label(np.any(free_, axis=0), structure=np.ones((3, 3), int))[0]
                for tp in (8.0, 0.5):
                    cand = search(obst, Wr, ridx(cn[0] + ux * t_s, cn[1] + uy * t_s), ridx(cn[0] + ux * t_e, cn[1] + uy * t_e), tp, free_, lab_)
                    if not cand:
                        DBG.append("ora_nopath_" + kind); break
                    if len(cand) * G < MIN_RUN:
                        continue
                    ds_ = path_dirs(cand)
                    P_ = simplify([(X0 + c[1] * G, Y0 + c[0] * G) for c in cand], 0.3)
                    nx, ny = -(P_[1][1] - P_[0][1]), P_[1][0] - P_[0][0]
                    nn = math.hypot(nx, ny) or 1e-9; nx, ny = nx / nn, ny / nn
                    ax0, ay0 = P_[0]
                    uw2 = sorted(uw, key=lambda u: (u[0][0] - ax0) * nx + (u[0][1] - ay0) * ny)
                    polys = [offset_pts(P_, (k - (n - 1) / 2) * pe) for k in range(n)]
                    CUR_OWN[:] = [u[2].GetNetCode() for u in uw2]
                    if kind == "split":
                        r_ = row_split(polys, P_, n, pe, w, clr, vd, allpads, skip, valid, lay0, oth0, accepted)
                        if r_[0] is None:
                            DBG.append("ora_rowsplit_" + str(r_[3])[:12]); continue
                        split_res = (cand, lay0, ds_, uw2, polys, P_, r_); break
                    elif valid(polys, lay0, skip, w, clr, accepted):
                        path, lay, ds, uw = cand, lay0, ds_, uw2; break
            if split_res:
                path, lay, ds, uw, polys, P_, _r = split_res
        for layer in (LAYS if not ORA else ()):
            if E350:
                obst = edge | laid_masks[layer]
                free_ = mk_free(layer, skip, w, clr, n, pe, obst, Wr)
            else:
                obst = pad_mask(layer, skip, clr) | edge | laid_masks[layer]
                free_ = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]   # once per layer, not per search
            lab_ = label(np.any(free_, axis=0), structure=np.ones((3, 3), int))[0]
            ts = t_s
            while ts <= t_s + MAX_START_SHIFT and ts < t_e - MIN_RUN and not path:   # start further out when the pin field blocks it
                for tp in (8.0, 0.5):      # first a heavy turn cost (long straight runs), then the cheap one
                    cand = search(obst, Wr, ridx(cn[0] + ux * ts, cn[1] + uy * ts), ridx(cn[0] + ux * t_e, cn[1] + uy * t_e), tp, free_, lab_)
                    if not cand:
                        break   # no route at all: the other turn cost explores the same states and fails too
                    if len(cand) * G < MIN_RUN:
                        continue
                    ds_ = path_dirs(cand)
                    P_ = simplify([(X0 + c[1] * G, Y0 + c[0] * G) for c in cand], 0.3)
                    nx, ny = -(P_[1][1] - P_[0][1]), P_[1][0] - P_[0][0]
                    nn = math.hypot(nx, ny) or 1e-9; nx, ny = nx / nn, ny / nn
                    ax0, ay0 = P_[0]
                    uw2 = sorted(uw, key=lambda u: (u[0][0] - ax0) * nx + (u[0][1] - ay0) * ny)
                    polys = [offset_pts(P_, (k - (n - 1) / 2) * pe) for k in range(n)]
                    CUR_OWN[:] = [u[2].GetNetCode() for u in uw2]
                    if valid(polys, layer, skip, w, clr, accepted):
                        path, lay, ds, uw = cand, layer, ds_, uw2
                        break
                if path:
                    break
                ts += 0.5
            if path:
                break
        if not path and SPLIT and not ORA:
            for lay0 in LAYS:
                oth0 = pcbnew.B_Cu if lay0 == pcbnew.F_Cu else pcbnew.F_Cu
                oA = pad_mask(lay0, skip, clr) | edge | laid_masks[lay0]
                oB = pad_mask(oth0, skip, clr) | edge | laid_masks[oth0]
                ii_, jj_ = np.mgrid[0:H, 0:W]
                proj = ((X0 + jj_ * G - cn[0]) * ux + (Y0 + ii_ * G - cn[1]) * uy)
                for fr in (0.5, 0.35, 0.65):
                    cut = t_s + fr * (t_e - t_s)
                    obst = np.where(proj < cut, oA, oB)
                    free_ = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]
                    lab_ = label(np.any(free_, axis=0), structure=np.ones((3, 3), int))[0]
                    for tp in (8.0, 0.5):
                        rec.setdefault("split_dbg", []).append("%s%.2f" % ("F" if lay0 == pcbnew.F_Cu else "B", fr))
                        cand = search(obst, Wr, ridx(cn[0] + ux * t_s, cn[1] + uy * t_s), ridx(cn[0] + ux * t_e, cn[1] + uy * t_e), tp, free_, lab_)
                        if not cand:
                            break
                        if len(cand) * G < MIN_RUN:
                            continue
                        ds_ = path_dirs(cand)
                        P_ = simplify([(X0 + c[1] * G, Y0 + c[0] * G) for c in cand], 0.3)
                        nx, ny = -(P_[1][1] - P_[0][1]), P_[1][0] - P_[0][0]
                        nn = math.hypot(nx, ny) or 1e-9; nx, ny = nx / nn, ny / nn
                        ax0, ay0 = P_[0]
                        uw2 = sorted(uw, key=lambda u: (u[0][0] - ax0) * nx + (u[0][1] - ay0) * ny)
                        polys = [offset_pts(P_, (k - (n - 1) / 2) * pe) for k in range(n)]
                        CUR_OWN[:] = [u[2].GetNetCode() for u in uw2]
                        vd = tomm(nc.GetViaDiameter()) if nc else 0.6
                        r_ = row_split(polys, P_, n, pe, w, clr, vd, allpads, skip, valid, lay0, oth0, accepted)
                        rec["split_dbg"][-1] += ":" + str(r_[3])[:30]
                        if r_[0] is not None:
                            split_res = (cand, lay0, ds_, uw2, polys, P_, r_)
                            break
                    if split_res:
                        break
                if split_res:
                    break
            if split_res:
                path, lay, ds, uw, polys, P_, _r = split_res[0], split_res[1], split_res[2], split_res[3], split_res[4], split_res[5], split_res[6]
        if not path:
            if E460_LOG:
                rec.update(r460=dict(search=dict(_c460(SWL[_d0[0]:])), dbg=dict(_c460(x.split()[0] for x in DBG[_d0[1]:])), pads=dict(_c460(x for x in DBG[_d0[1]:] if x.startswith("pad"))), stops=[x for x in STOPS[_d0[2]:] if x.get("kind") == "pad"][:6]))
            rec.update(laid=False, why="no_path"); groups_out.append(rec); continue
        other = pcbnew.B_Cu if lay == pcbnew.F_Cu else pcbnew.F_Cu
        rowmatch = None
        if ROWS_FILE or split_res:
            gparts = {S} | fparts
            rowmatch = [r_ for r_ in json.load(open(ROWS_FILE))["rows"] if r_["a"] in gparts and r_["b"] in gparts] if ROWS_FILE else []
            if split_res:
                rowmatch = rowmatch or [dict(a="x", b="y")]
        first = second = vias = None
        if rowmatch:
            vd = tomm(nc.GetViaDiameter()) if nc else 0.6
            vdrill = tomm(nc.GetViaDrill()) if nc else 0.3
            first, second, vias, rinfo = row_split(polys, P_, n, pe, w, clr, vd, allpads, skip, valid, lay, other, accepted)
            ROWS_INFO.append(dict(group=len(groups_out), parts=sorted(gparts), rows=len(rowmatch), wires=n, ok=first is not None,
                                  info=rinfo if first is not None else dict(why=rinfo)))
        if first is not None:
            idx = int(rinfo["frac"] * len(path))
            for (i, j), d in list(zip(path, ds))[:idx + 2]:
                paint(laid_masks[lay], i, j, d, PW)
            for (i, j), d in list(zip(path, ds))[max(idx - 2, 0):]:
                paint(laid_masks[other], i, j, d, PW)
            accepted.setdefault(lay, []).extend(first); accepted.setdefault(other, []).extend(second)
        else:
            for (i, j), d in zip(path, ds):
                paint(laid_masks[lay], i, j, d, PW)
            accepted.setdefault(lay, []).extend(polys)
        for k, (ne, fe, p, q) in enumerate(uw):
            pts = first[k] if first is not None else polys[k]
            ent = dict(net=p.GetNetname(), near=p.GetParentFootprint().GetReference() + "-" + p.GetNumber(),
                       far=q.GetParentFootprint().GetReference() + "-" + q.GetNumber(), w=w, clr=clr,
                       layer="F.Cu" if lay == pcbnew.F_Cu else "B.Cu", pts=[[round(x, 3), round(y, 3)] for x, y in pts],
                       group=len(groups_out))
            segs_ = [(pts, lay)]
            if first is not None:
                ent.update(layer2="F.Cu" if other == pcbnew.F_Cu else "B.Cu", pts2=[[round(x, 3), round(y, 3)] for x, y in second[k]],
                           via=[round(vias[k][0], 3), round(vias[k][1], 3)], vd=vd, vdrill=vdrill)
                segs_.append((second[k], other))
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(mm(vias[k][0]), mm(vias[k][1]))); v.SetWidth(mm(vd)); v.SetDrill(mm(vdrill))
                v.SetNetCode(p.GetNetCode()); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                board.Add(v)
            lanes_out.append(ent)
            for sp, sl in segs_:
                for (x1, y1), (x2, y2) in zip(sp, sp[1:]):
                    if math.hypot(x2 - x1, y2 - y1) < 1e-4:
                        continue
                    t = pcbnew.PCB_TRACK(board)
                    t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
                    t.SetWidth(mm(w)); t.SetLayer(sl); t.SetNetCode(p.GetNetCode())
                    board.Add(t)
        rec.update(laid=True, layer="F" if lay == pcbnew.F_Cu else "B", length_mm=round(len(path) * G, 1), start_mm=0)
        groups_out.append(rec)
    pcbnew.SaveBoard(dst, board)
    import collections as _c
    cnt_ = _c.Counter((x.split(' ')[0] if not x.startswith('rowdbg') else 'rowdbg') for x in DBG)
    e340 = None
    if E340_LOG:
        pads_ = [x for x in STOPS if x["kind"] == "pad"]
        e340 = dict(causes=dict(_c.Counter(CAUSES)), stops=len(STOPS), by_kind=dict(_c.Counter(x["kind"] for x in STOPS)), pad=len(pads_),
                    pad_near=sum(1 for x in pads_ if x.get("dist", 1e9) <= 3.0), pad_shallow=sum(1 for x in pads_ if x.get("depth", 1e9) < G),
                    pad_both=sum(1 for x in pads_ if x.get("dist", 1e9) <= 3.0 and x.get("depth", 1e9) < G))
    _stamp(); _tm['total_s'] = round(time.time() - T0, 1)
    print(json.dumps(dict(timing=_tm, e340=e340, dbg_counts=dict(cnt_), rows=ROWS_INFO, dbg=DBG[:60], groups=groups_out, lanes=lanes_out, wires=len(lanes_out), laid=sum(1 for r in groups_out if r.get("laid")),
                          nets=[l["net"] for l in lanes_out])))


if __name__ == "__main__":
    if __import__("os").environ.get("PCB_PLAN_BEST_OF", "") not in ("", "0", "1"):   # E369: best of K whole-board plans
        from router.fr_keepout import plan_best_of
        plan_best_of.run(sys.argv[1], sys.argv[2])
    elif __import__("os").environ.get("E359_GRID") == "both":   # E359: coarse and 0.125 mm grids, keep the one with more laid mm
        from router.fr_keepout import lay_both
        lay_both.run(sys.argv[1], sys.argv[2])
    else:
        main()
