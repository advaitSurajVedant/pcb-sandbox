"""E472 s2 (from s1; env E472_ROW=a|b|c: a flip rows only, b turn-aware only, c both; E472_PADM=box|euclid for the pad gate): dry fit. Karabas bus ribbons laid one after another by a band-wide 0.05 mm grid A* between the real fan ends (taper where blocked).
Run: /usr/bin/python3 scripts/e472_s1.py -> runs/builder/e472/s1.json, s1_nets.md, lay.kicad_pcb. No router change, no job.
Setup (parts, free sides, fan depths gF, bundles) = scripts/e470_s2.py lines 1-304 exec'd; grid/edge/rule-area masks = scripts/e471_s1.py lines 1-87.
The tail (joint fans, pad-hit/clash/fit counts, written board) = scripts/e470_s2.py lines 375-497, patched (see TAILPATCH)."""
import sys, os, math, json, collections, heapq, time
sys.path.insert(0, ".")
S = open("scripts/e470_s2.py").read().split("\n")
exec("\n".join(S[:304]), globals())
FLIP = [x for x in os.environ.get("E472_FLIP", "").split(",") if x]
for gk_ in GK:
    if gk_[0] in FLIP or ("%s@%d" % (gk_[0], gk_[2])) in FLIP: SIDE[gk_] = -SIDE[gk_]
ROW = os.environ.get("E472_ROW", "c")
if ROW in ("a", "c"):
    for gk_ in GK:
        g_ = groups[gk_]; ax_ = g_["ax"]
        cg = np.mean([pc[ax_] for pc in g_["pcs"]])
        oth = []
        for bi_, end_ in g_["bundles"]:
            b_ = B[bi_]; oe = "pcb" if end_ == "a" else "pca"
            oth += [pc[ax_] for pc in b_[oe]]
        want = 1 if np.mean(oth) > cg else -1
        if SIDE[gk_] != want: print("auto flip", gk_[0], SIDE[gk_], "->", want)
        SIDE[gk_] = want
    resv.update({gk_: groups[gk_]["rect"][SIDE[gk_]] for gk_ in GK})
    for gk_ in GK:
        g_ = groups[gk_]
        g_["F"] = {lay: group_F(g_["pins"], g_["pcs"], g_["ax"], SIDE[gk_], lay, g_["nl"]) for lay in (BL, FL)}
        g_["Fmax"] = max(g_["F"].values())
        for lay in (BL, FL): gF[(gk_, lay)] = g_["F"][lay]
if FLIP: print("flipped sides of", FLIP)
OUT = "runs/builder/e472/s2_%s/" % ROW; os.makedirs(OUT, exist_ok=True)
S1 = open("scripts/e471_s1.py").read().split("\n")
M = {"__name__": "e471m"}
exec("\n".join(S1[:87]), M)
from scipy.ndimage import distance_transform_edt as EDT, label as LABEL
mG, mH, mW, mrc = M["G"], M["H"], M["W"], M["rc"]
mx0, my0 = M["X0"], M["Y0"]
medge = M["edge_raw"] | M["ra"]
mpads = M["pads"]
BAND_T = (0.3, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0)
DF = 1.2      # straight run (mm) either side of a via row before lanes fan to the via pitch
VIAPEN = 2.0
T0 = time.time()
print("setup %.0fs grid %dx%d w=%.3f pe=%.3f" % (time.time() - T0, mH, mW, w, pe), flush=True)

PADS = []
for p in mpads:
    bb_ = p.GetBoundingBox()
    r0, c0 = mrc(mm(bb_.GetLeft()), mm(bb_.GetTop())); r1, c1 = mrc(mm(bb_.GetRight()), mm(bb_.GetBottom()))
    PADS.append((p.GetNetname(), p.IsOnLayer(FL), p.IsOnLayer(BL), max(r0, 0), max(c0, 0), r1 + 1, c1 + 1))


def cell(x, y):
    r, c = mrc(x, y)
    return r, c


def inb(r, c): return 0 <= r < mH and 0 <= c < mW


def pad_edge_mask(layer, netnames):
    m = medge.copy()
    for nn, onF, onB, r0, c0, r1, c1 in PADS:
        if nn in netnames: continue
        if (onF if layer == FL else onB): m[r0:r1, c0:c1] = True
    return m


def raster_pts(pts_list):
    m = np.zeros((mH, mW), bool)
    for a, b in pts_list:
        k = max(2, int(math.dist(a, b) / 0.04) + 1)
        t = np.linspace(0, 1, k)
        xs_ = a[0] + (b[0] - a[0]) * t; ys_ = a[1] + (b[1] - a[1]) * t
        rr = np.rint((ys_ - my0) / mG).astype(int); cc = np.rint((xs_ - mx0) / mG).astype(int)
        ok = (rr >= 0) & (rr < mH) & (cc >= 0) & (cc < mW)
        m[rr[ok], cc[ok]] = True
    return m


INF = np.float32(1e9)


def dist_mm(mask):
    return (EDT(~mask) * mG).astype(np.float32) if mask.any() else np.full((mH, mW), INF, np.float32)


# ---------------------------------------------------------------- geometry of a fan end
def Fval(bb, e, lay): return bb.get("Fv", {}).get((e, lay), gF[(bb["g" + e], lay)])


def end_geom(bb, e, lay):
    gk = bb["g" + e]; g = groups[gk]; ax = g["ax"]; s = SIDE[gk]; n = bb["n"]
    pcs = bb["pc" + e]
    A = g["A0pos"][s] + s * Fval(bb, e, lay)
    lat = 1 - ax
    ctr = sum(pc[lat] for pc in pcs) / n
    C = (A, ctr) if ax == 0 else (ctr, A)
    d_out = (s, 0) if ax == 0 else (0, s)
    sg = 1 if e == "a" else -1
    u = (sg * d_out[0], sg * d_out[1]); ln = (-u[1], u[0])
    co = [pc[0] * ln[0] + pc[1] * ln[1] for pc in pcs]
    order = sorted(range(n), key=lambda i: co[i])
    rank = {i: k for k, i in enumerate(order)}
    return dict(C=C, d_out=d_out, ln=ln, rank=rank)


def lane_pt(eg, k, n):
    o = (k - (n - 1) / 2) * pe
    return (eg["C"][0] + eg["ln"][0] * o, eg["C"][1] + eg["ln"][1] * o)


def lane_ends_pts(bb, e, lay, rank_ref=None):
    """pin index -> lane end point; lanes follow the A-end ranking"""
    eg = end_geom(bb, e, lay)
    rk = rank_ref if rank_ref is not None else eg["rank"]
    return eg, {i: lane_pt(eg, rk[i], bb["n"]) for i in range(bb["n"])}


# ---------------------------------------------------------------- state
laid_pieces = []          # dict(net, layer, a, b)  actual lanes of laid bundles
approx = {}               # bundle idx -> list(dict(net, a, b)) pin->fan-end lines, both layers, until the bundle is laid / always kept
laid_vias = []            # dict(net, pos)
for bi_, bb in enumerate(B):
    bb["idx"] = bi_
for bb in B:
    lst = []
    for e in "ab":
        lay_ = max((FL, BL), key=lambda l: Fval(bb, e, l))
        eg, pts = lane_ends_pts(bb, e, lay_)
        for i in range(bb["n"]): lst.append(dict(net=bb["names"][i], a=bb["pc" + e][i], b=pts[i]))
    approx[bb["idx"]] = lst


def obstacle_fields(bb, names):
    """band-inflated free masks per layer + single-lane free masks"""
    n = bb["n"]; half = ((n - 1) * pe + w) / 2 + CLR
    fr, sl, dpd, slx = {}, {}, {}, {}
    vm = raster_pts([(v["pos"], v["pos"]) for v in laid_vias if v["net"] not in names]) if any(v["net"] not in names for v in laid_vias) else np.zeros((mH, mW), bool)
    DV = dist_mm(vm)
    for l in (FL, BL):
        DP = dist_mm(pad_edge_mask(l, set()))
        segs = [(q["a"], q["b"]) for q in laid_pieces if q["layer"] == l and q["net"] not in names]
        for k_, lst in approx.items():
            if k_ == bb["idx"]: continue
            segs += [(q["a"], q["b"]) for q in lst if q["net"] not in names]
        DS = dist_mm(raster_pts(segs)) if segs else np.full((mH, mW), INF, np.float32)
        fr[l] = (DP > half) & (DS > half + w / 2 + 0.03) & (DV > half + VD / 2 + 0.03)
        sl[l] = (DP > w / 2 + CLR) & (DS > w + CLR + 0.03) & (DV > w / 2 + VD / 2 + CLR + 0.03)
        dpd[l] = (DP, DS)
        slx[l] = (DS > w + CLR + 0.03) & (DV > w / 2 + VD / 2 + CLR + 0.03)
    DPall = np.minimum(dpd[FL][0], dpd[BL][0])
    rv = (n - 1) * VP / 2 + VD / 2 + CLR
    viaok = (DPall > rv) & fr[FL] & fr[BL] & (DV > rv)
    return fr, sl, viaok, slx


def los(fr, a, b):
    k = max(2, int(math.dist(a, b) / 0.025) + 2)
    t = np.linspace(0, 1, k)
    rr = np.rint((a[1] + (b[1] - a[1]) * t - my0) / mG).astype(int); cc = np.rint((a[0] + (b[0] - a[0]) * t - mx0) / mG).astype(int)
    if rr.min() < 0 or cc.min() < 0 or rr.max() >= mH or cc.max() >= mW: return False
    return bool(fr[rr, cc].all())


def simp_checked(pts, fr, i=None, j=None):
    """Douglas-Peucker-like, but a segment is only kept if it stays inside the band-free mask (true re-check); else split at the worst point"""
    out = []
    stack = [(0, len(pts) - 1)]
    keep = {0, len(pts) - 1}
    while stack:
        i, j = stack.pop()
        if j <= i + 1: continue
        if los(fr, pts[i], pts[j]): continue
        a, b = pts[i], pts[j]
        L_ = math.dist(a, b) or 1e-9
        dm, im = -1, i + 1
        for k in range(i + 1, j):
            d = abs((b[0] - a[0]) * (a[1] - pts[k][1]) - (a[0] - pts[k][0]) * (b[1] - a[1])) / L_
            if d > dm: dm, im = d, k
        keep.add(im); stack += [(i, im), (im, j)]
    return [pts[k] for k in sorted(keep)]


def astar(fr, viaok, src, dst, la, lb, hop):
    """fr: dict layer->free; cells src/dst (r,c); la start layer, lb end layer; hop => exactly one layer change at a viaok cell. returns [(layer, r, c)] or None"""
    L2 = (FL, BL)
    goal = (lb, 1 if hop else 0, dst[0], dst[1])
    start = (la, 0, src[0], src[1])
    if not fr[la][src] or not fr[lb][dst]: return None
    if not hop:
        lab, _ = LABEL(fr[la], structure=np.ones((3, 3)))
        if lab[src] == 0 or lab[src] != lab[dst]: return None
    D = [(-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.4142), (-1, 1, 1.4142), (1, -1, 1.4142), (1, 1, 1.4142)]
    g0 = {start: 0.0}; par = {}
    pq = [(math.hypot(dst[0] - src[0], dst[1] - src[1]), 0.0, start)]
    pops = 0
    while pq:
        f, g, st = heapq.heappop(pq)
        if g0.get(st, 1e18) < g - 1e-9: continue
        pops += 1
        if pops > 4000000: return None
        if st == goal:
            path = [st]
            while st in par: st = par[st]; path.append(st)
            return [(p[0], p[2], p[3]) for p in path[::-1]]
        l, u, r, c = st
        if hop and u == 0 and viaok[r, c] and fr[BL if l == FL else FL][r, c] and l == la:
            nl = BL if l == FL else FL
            ns = (nl, 1, r, c); ng = g + VIAPEN / mG
            if ng < g0.get(ns, 1e18):
                g0[ns] = ng; par[ns] = st
                heapq.heappush(pq, (ng + math.hypot(dst[0] - r, dst[1] - c), ng, ns))
        F_ = fr[l]
        for dr, dc, wt in D:
            nr, nc = r + dr, c + dc
            if 0 <= nr < mH and 0 <= nc < mW and F_[nr, nc]:
                ng = g + wt; ns = (l, u, nr, nc)
                if ng < g0.get(ns, 1e18):
                    g0[ns] = ng; par[ns] = st
                    heapq.heappush(pq, (ng + math.hypot(dst[0] - nr, dst[1] - nc), ng, ns))
    return None


def jump_astar(fr, viaok, Ta, Tb, la, lb, hop, lmin):
    """turn-aware: path = straight runs of length >= lmin (or one run Ta->Tb), 8 directions; via only at a node. returns [(layer,x,y)] or None"""
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1), (0.70710678, 0.70710678), (-0.70710678, 0.70710678), (0.70710678, -0.70710678), (-0.70710678, -0.70710678)]
    RL = [lmin * k for k in (1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24)]
    smp = np.arange(0, RL[-1] + 0.025, 0.025)
    def key(l, x, y, u): return (l, round(x * 10), round(y * 10), u)
    def maxrun(l, x, y, d):
        xs = x + d[0] * smp; ys = y + d[1] * smp
        rr = np.rint((ys - my0) / mG).astype(int); cc = np.rint((xs - mx0) / mG).astype(int)
        ok = (rr >= 0) & (rr < mH) & (cc >= 0) & (cc < mW)
        v = np.zeros(len(smp), bool); v[ok] = fr[l][rr[ok], cc[ok]]
        bad = np.nonzero(~v)[0]
        return smp[bad[0] - 1] if len(bad) else smp[-1]
    st0 = key(la, Ta[0], Ta[1], 0)
    pos = {st0: (la, Ta[0], Ta[1])}; g0 = {st0: 0.0}; par = {}
    pq = [(math.dist(Ta, Tb), 0.0, st0)]; pops = 0
    while pq:
        f, g, st = heapq.heappop(pq)
        if g0.get(st, 1e18) < g - 1e-9: continue
        pops += 1
        if pops > int(os.environ.get("E472_POPS", "60000")): return None
        l, x, y = pos[st]; u = st[3]
        if l == lb and (not hop or u == 1):
            dg = math.dist((x, y), Tb)
            if dg < 1e-6 or (dg >= lmin and los(fr[l], (x, y), Tb)) or (st == st0 and los(fr[l], (x, y), Tb)):
                path = [pos[st]]; s_ = st
                while s_ in par: s_ = par[s_]; path.append(pos[s_])
                path = path[::-1]; path.append((l, Tb[0], Tb[1]))
                return path
        if hop and u == 0 and l == la:
            r_, c_ = cell(x, y)
            nl = BL if l == FL else FL
            if inb(r_, c_) and viaok[r_, c_] and fr[nl][r_, c_]:
                ns = key(nl, x, y, 1); ng = g + VIAPEN
                if ng < g0.get(ns, 1e18):
                    g0[ns] = ng; par[ns] = st; pos[ns] = (nl, x, y)
                    heapq.heappush(pq, (ng + math.dist((x, y), Tb), ng, ns))
        for d in dirs:
            mr = maxrun(l, x, y, d)
            for L_ in RL:
                if L_ > mr: break
                nx, ny = x + d[0] * L_, y + d[1] * L_
                ns = key(l, nx, ny, u)
                ng = g + L_
                if ng < g0.get(ns, 1e18):
                    g0[ns] = ng; par[ns] = st; pos[ns] = (l, nx, ny)
                    heapq.heappush(pq, (ng + math.dist((nx, ny), Tb), ng, ns))
    return None


def taper_end(eg, lanes, fr, sl, lay, n):
    tst = float(os.environ.get("E472_STUBK", "1.0")) * (n - 1) * pe / 2 + 0.25
    BAND_T = [tst + 0.25 * k for k in range(0, 24)]
    """smallest t (mm) such that T=C+d*t is band-free and every lane runs single-lane-free from its fan end to T. returns (t, status)"""
    C, d = eg["C"], eg["d_out"]
    r, c = cell(*C)
    c_free = inb(r, c) and bool(fr[lay][r, c])
    for t in BAND_T:
        T = (C[0] + d[0] * t, C[1] + d[1] * t)
        rt, ct = cell(*T)
        if not (inb(rt, ct) and fr[lay][rt, ct]): continue
        ok = True
        for i, P in lanes.items():
            if not los(sl[lay], P, (P[0] + d[0] * t, P[1] + d[1] * t)): ok = False; break
        if ok: return t, ("free" if (t == BAND_T[0] and c_free) else "tapered")
    return None, "blocked"


def polyline_cut(P, dist_, from_end):
    """drop arclength dist_ from the end (or start); returns the shortened polyline"""
    P = list(P) if not from_end else list(P)[::-1]
    rem = dist_
    while len(P) >= 2:
        L_ = math.dist(P[0], P[1])
        if L_ > rem + 1e-9:
            t = rem / L_
            P[0] = (P[0][0] + (P[1][0] - P[0][0]) * t, P[0][1] + (P[1][1] - P[0][1]) * t)
            break
        rem -= L_; P = P[1:]
    return P[::-1] if from_end else P


def chamfer(Q, omax):
    """cut each interior corner so the offset lanes keep their order: cut r = omax*tan(turn/2)+0.05, capped at half the adjacent segments; counts tight corners"""
    if len(Q) < 3: return Q, 0
    tight = 0; out = [Q[0]]
    for i in range(1, len(Q) - 1):
        a, b, c = Q[i - 1], Q[i], Q[i + 1]
        l1, l2 = math.dist(a, b), math.dist(b, c)
        u1 = ((b[0] - a[0]) / l1, (b[1] - a[1]) / l1); u2 = ((c[0] - b[0]) / l2, (c[1] - b[1]) / l2)
        cs = max(-1.0, min(1.0, u1[0] * u2[0] + u1[1] * u2[1])); th = math.acos(cs)
        if th < math.radians(3): out.append(b); continue
        r = omax * math.tan(th / 2) + 0.05
        cap1 = l1 * (0.5 if i > 1 else 0.98); cap2 = l2 * (0.5 if i < len(Q) - 2 else 0.98)
        r2 = min(r, cap1, cap2)
        if r2 < r - 1e-9: tight += 1
        out += [(b[0] - u1[0] * r2, b[1] - u1[1] * r2), (b[0] + u2[0] * r2, b[1] + u2[1] * r2)]
    out.append(Q[-1])
    return dedupe(out), tight


def dedupe(P):
    out = [P[0]]
    for p in P[1:]:
        if math.dist(p, out[-1]) > 1e-4: out.append(p)
    return out


def path_len(P): return sum(math.dist(p, q) for p, q in zip(P, P[1:]))


def funnel_end(bb, e, lay, eg, rank, fr, sl, slx):
    """taper by funnel: each lane leaves its pin at the pin's own lateral position (through the pad gaps) straight out for s mm, then converges at <=45 deg to the ribbon pitch; band from there.
    returns (eg2, lanes2, pre, t, status) or None"""
    n = bb["n"]; pcs = bb["pc" + e]; C, d, ln = eg["C"], eg["d_out"], eg["ln"]
    cc_ = C[0] * ln[0] + C[1] * ln[1]
    q = {i: pcs[i][0] * ln[0] + pcs[i][1] * ln[1] - cc_ for i in range(n)}
    o = {i: (rank[i] - (n - 1) / 2) * pe for i in range(n)}
    conv = max(abs(q[i] - o[i]) for i in range(n)) + 0.25
    lm = {i: slx[lay] & (dist_mm(pad_edge_mask(lay, {bb["names"][i]})) > w / 2 + CLR) for i in range(n)}      # a lane may touch its own pin's pads
    for s_ in (0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0):
        P = {i: (C[0] + ln[0] * q[i], C[1] + ln[1] * q[i]) for i in range(n)}
        P2 = {i: (P[i][0] + d[0] * s_, P[i][1] + d[1] * s_) for i in range(n)}
        T0 = (C[0] + d[0] * (s_ + conv), C[1] + d[1] * (s_ + conv))
        tl = {i: (T0[0] + ln[0] * o[i], T0[1] + ln[1] * o[i]) for i in range(n)}
        if not all((s_ == 0 or los(lm[i], P[i], P2[i])) and los(lm[i], P2[i], tl[i]) for i in range(n)): continue
        eg2 = dict(eg, C=T0)
        t, st = taper_end(eg2, tl, fr, sl, lay, n)
        if t is None: continue
        pre = {i: ([P[i]] if s_ == 0 else [P[i], P2[i]]) for i in range(n)}
        return eg2, tl, pre, t, "funnel(s=%.1f)" % s_
    return None


def try_option(bb, la, lb, fields):
    fr, sl, viaok, slx = fields
    n = bb["n"]; hop = la != lb
    ega, pa_ = lane_ends_pts(bb, "a", la)
    egb, pb_ = lane_ends_pts(bb, "b", lb, rank_ref=ega["rank"])      # lanes keep the A-end order
    ta, sa = taper_end(ega, pa_, fr, sl, la, n)
    tb, sb = taper_end(egb, pb_, fr, sl, lb, n)
    prea = preb = None
    if ta is None:
        fz = funnel_end(bb, "a", la, ega, ega["rank"], fr, sl, slx)
        if fz: ega, pa_, prea, ta, sa = fz
    if tb is None:
        fz = funnel_end(bb, "b", lb, egb, ega["rank"], fr, sl, slx)
        if fz: egb, pb_, preb, tb, sb = fz
    info = dict(la=LN[la], lb=LN[lb], end_a=sa, end_b=sb, t_a=ta, t_b=tb)
    if ta is None or tb is None: info["why"] = "end blocked"; return None, info
    Ta = (ega["C"][0] + ega["d_out"][0] * ta, ega["C"][1] + ega["d_out"][1] * ta)
    Tb = (egb["C"][0] + egb["d_out"][0] * tb, egb["C"][1] + egb["d_out"][1] * tb)
    if ROW in ("b", "c"):
        lmin = (n - 1) * pe + 0.1
        cp = jump_astar(fr, viaok, Ta, Tb, la, lb, hop, lmin)
        if cp is None: info["why"] = "no path (turn-aware)"; return None, info
        pts = [(x_, y_) for (_, x_, y_) in cp]
    else:
        cp = astar(fr, viaok, cell(*Ta), cell(*Tb), la, lb, hop)
        if cp is None: info["why"] = "no path"; return None, info
        pts = [(mx0 + c * mG, my0 + r * mG) for (_, r, c) in cp]
    pts[0] = Ta; pts[-1] = Tb
    if hop:
        iv = next(k for k in range(len(cp) - 1) if cp[k][0] != cp[k + 1][0])
        P1 = simp_checked(pts[:iv + 1], fr[la]); P2 = simp_checked(pts[iv + 1:], fr[lb])
        V = pts[iv]
        P1 = dedupe(P1); P2 = dedupe(P2)
        d1 = min(DF, max(path_len(P1) - 0.1, 0.0)); d2 = min(DF, max(path_len(P2) - 0.1, 0.0))
        X1 = polyline_cut(P1, d1, True) if len(P1) > 1 else P1
        X2 = polyline_cut(P2, d2, False) if len(P2) > 1 else P2
        # X1 ends d1 before V, X2 starts d2 after V (points 'before V' / 'after V')
        x1, x2 = X1[-1], X2[0]
        nv = (x2[0] - x1[0], x2[1] - x1[1]); L_ = math.hypot(*nv) or 1e-9
        lnv = (-nv[1] / L_, nv[0] / L_)
        Q1 = dedupe([ega["C"], Ta] + [p for p in X1[1:]])
        Q2 = dedupe([p for p in X2[:-1]] + [Tb, egb["C"]]) if len(X2) > 1 else dedupe([x2, Tb, egb["C"]])
        if len(Q1) < 2 or len(Q2) < 2: info["why"] = "hop too short"; return None, info
        total = path_len(Q1) + path_len(Q2) + d1 + d2
        om = (n - 1) * pe / 2
        Q1, t1 = chamfer(Q1, om); Q2, t2 = chamfer(Q2, om); info["tight"] = t1 + t2
        res = dict(prea=prea, preb=preb, kind="hop", Q1=Q1, Q2=Q2, V=V, lnv=lnv, ega=ega, egb=egb, pa=pa_, pb=pb_, len=total, la=la, lb=lb)
    else:
        Pm = simp_checked(pts, fr[la])
        Q = dedupe([ega["C"], Ta] + Pm[1:-1] + [Tb, egb["C"]])
        Q, tc = chamfer(Q, (n - 1) * pe / 2); info["tight"] = tc
        res = dict(prea=prea, preb=preb, kind="one", Q=Q, ega=ega, egb=egb, pa=pa_, pb=pb_, len=path_len(Q), la=la, lb=lb)
    info["mm"] = round(res["len"], 1)
    return res, info


def offset_lim(P, off):
    """offset polyline; at a corner whose mitre would exceed 2.5*|off| use a bevel (two points) instead of the spike"""
    segs = []
    for (ax_, ay_), (bx_, by_) in zip(P, P[1:]):
        L_ = math.hypot(bx_ - ax_, by_ - ay_) or 1e-9
        nx, ny = -(by_ - ay_) / L_, (bx_ - ax_) / L_
        segs.append(((ax_ + nx * off, ay_ + ny * off), (bx_ + nx * off, by_ + ny * off)))
    pts = [segs[0][0]]
    for s1, s2 in zip(segs, segs[1:]):
        (x1, y1), (x2, y2) = s1; (x3, y3), (x4, y4) = s2
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        mp = None
        if abs(den) > 1e-9:
            t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
            mp = (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
        c0 = s1[1]
        if mp is not None and math.dist(mp, c0) <= 2.5 * max(abs(off), 0.05): pts.append(mp)
        else: pts += [s1[1], s2[0]]
    pts.append(segs[-1][1])
    return pts


def build_lanes(bb, res):
    """returns pieces(list), vias(list), polys(pin -> [first, last])"""
    n = bb["n"]; pcs_, vs = [], []
    polys = {}
    rankA = res["ega"]["rank"]
    for i in range(n):
        k = rankA[i]; o = (k - (n - 1) / 2) * pe
        if res["kind"] == "one":
            L1 = offset_lim(res["Q"], o)
            if res["prea"]: L1 = res["prea"][i] + L1
            if res["preb"]: L1 = L1 + res["preb"][i][::-1]
            for p, q in zip(L1, L1[1:]):
                if math.dist(p, q) > 1e-6: pcs_.append(dict(net=bb["names"][i], pin=None, layer=res["la"], a=p, b=q, w=w))
            polys[i] = [L1[0], L1[-1]]
        else:
            V = res["V"]; lnv = res["lnv"]; ov = (k - (n - 1) / 2) * VP
            vpos = (V[0] + lnv[0] * ov, V[1] + lnv[1] * ov)
            L1 = offset_lim(res["Q1"], o) + [vpos]; L2 = [vpos] + offset_lim(res["Q2"], o)
            if res["prea"]: L1 = res["prea"][i] + L1
            if res["preb"]: L2 = L2 + res["preb"][i][::-1]
            for LL, lay_ in ((L1, res["la"]), (L2, res["lb"])):
                for p, q in zip(LL, LL[1:]):
                    if math.dist(p, q) > 1e-6: pcs_.append(dict(net=bb["names"][i], pin=None, layer=lay_, a=p, b=q, w=w))
            vs.append(dict(net=bb["names"][i], pin=None, pos=vpos))
            polys[i] = [L1[0], L2[-1]]
    return pcs_, vs, polys


def lay_bundle(bb, names_extra=None):
    n = bb["n"]; names = set(bb["names"])
    D = bb["D"]
    direct = D < groups[bb["ga"]]["Fmax"] + groups[bb["gb"]]["Fmax"] + 3.0
    if direct:
        for lay in (FL, BL):
            Fa, Fb = gF[(bb["ga"], lay)], gF[(bb["gb"], lay)]
            f_ = min(1.0, max(D - 0.5, 0.5) / (Fa + Fb))
            bb.setdefault("Fv", {})[("a", lay)] = Fa * f_; bb["Fv"][("b", lay)] = Fb * f_
    fields = obstacle_fields(bb, names)
    tried = []; best = None
    for la, lb in ((FL, FL), (BL, BL)):
        res, info = try_option(bb, la, lb, fields); tried.append(info)
        if res and (best is None or res["len"] < best[0]["len"]): best = (res, info)
    if best is None:
        for la, lb in ((FL, BL), (BL, FL)):
            res, info = try_option(bb, la, lb, fields); tried.append(info)
            if res and (best is None or res["len"] < best[0]["len"]): best = (res, info)
    return best, tried, direct


pieces, vias, report = [], [], []
t_all = time.time()
order_b = sorted(range(len(B)), key=lambda i: B[i]["D"])
lanes_by = {}
for bi_ in order_b:
    bb = B[bi_]; n = bb["n"]
    t0 = time.time()
    best, tried, direct = lay_bundle(bb)
    info = dict(bundle=bb["key"], n=n, ga=str(bb["ga"]), gb=str(bb["gb"]), laid=False, direct=direct, tried=tried, split=False)
    if best is None:
        info["note"] = "no ribbon found"; report.append(info); print(info["bundle"], n, "NOT LAID", [t_.get("why") for t_ in tried], flush=True); continue
    res, oinfo = best
    ps, vs, polys = build_lanes(bb, res)
    bb["polys"] = polys; bb["lay_a"] = res["la"]; bb["lay_b"] = res["lb"]; bb["lay"] = res["la"]
    if direct:
        for lay_ in (FL, BL):
            gF[(bb["ga"], lay_)] = bb["Fv"][("a", lay_)]; gF[(bb["gb"], lay_)] = bb["Fv"][("b", lay_)]
    pieces += ps; vias += vs
    laid_pieces += ps; laid_vias += vs
    info.update(laid=True, layer=oinfo["la"] + ("->" + oinfo["lb"] if oinfo["la"] != oinfo["lb"] else ""), ribbon_mm=oinfo["mm"], vias=len(vs), tight=oinfo.get("tight"), end_a=oinfo["end_a"], end_b=oinfo["end_b"], t_a=oinfo["t_a"], t_b=oinfo["t_b"])
    info["pins"] = [dict(net=bb["names"][i], a=(bb["pa"][i].GetParentFootprint().GetReference(), bb["pa"][i].GetNumber()), b=(bb["pb"][i].GetParentFootprint().GetReference(), bb["pb"][i].GetNumber())) for i in range(n)]
    bb["info"] = info; report.append(info)
    print(info["bundle"], n, info["layer"], info["ribbon_mm"], oinfo["end_a"], oinfo["end_b"], "%.0fs" % (time.time() - t0), flush=True)

# ------- joint fans + counts: tail of e470 s2, patched
TAIL = "\n".join(S[374:497])
TAILPATCH = [('bb["lay"]))', 'bb["lay_" + end]))'),
             ('v["net"] == nm and (v["pin"]', 'v["net"] == nm and v["pin"] is not None and (v["pin"]'),
             ('OUT + "lay2.kicad_pcb"', 'OUT + "lay.kicad_pcb"'), ('OUT + "s2.json"', 'OUT + "s1_nets.json"'),
             ('OUT + "s2_table.md"', 'OUT + "s1_nets.md"'), ('OUT + "s2_padhits.json"', 'OUT + "s1_padhits.json"')]
for a_, b_ in TAILPATCH:
    assert a_ in TAIL, a_
    TAIL = TAIL.replace(a_, b_)
_ph_orig = pad_hit
def pad_hit_euclid(net, lay, a, b, wd):
    m = wd / 2 + CLR - TOL
    k = max(2, int(math.dist(a, b) / 0.05))
    for p in pads:
        if p.GetNetCode() == net or not p.IsOnLayer(lay): continue
        x0, y0, x1, y1 = pbox[id(p)]
        if max(a[0], b[0]) < x0 - m or min(a[0], b[0]) > x1 + m or max(a[1], b[1]) < y0 - m or min(a[1], b[1]) > y1 + m: continue
        for i in range(k + 1):
            t = i / k; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
            if dx * dx + dy * dy < m * m: return True
    return False
if os.environ.get("E472_PADM", "box") == "euclid": pad_hit = pad_hit_euclid
exec(TAIL, globals())
ALT = {}
for nm_, fn_ in (("box", _ph_orig), ("euclid", pad_hit_euclid)):
    tot = lane = 0.0
    for q in pieces:
        if fn_(netcode[q["net"]], q["layer"], q["a"], q["b"], q["w"]):
            L_ = math.dist(q["a"], q["b"]); tot += L_; lane += L_ if q["pin"] is None else 0
    ALT[nm_] = (round(tot, 1), round(lane, 1))
print("PADMODEL total/lane mm", ALT)
# ------- end-point status table (per lane, per end) and side-by-side count-once
ep = collections.Counter()
for r in report:
    if r["laid"]:
        for e in "ab": ep[r["end_" + e]] += r["n"]
lanes_ok = sum(r["n"] for r in report if r["laid"] and r["end_a"] != "blocked" and r["end_b"] != "blocked")
sbs_all = [dict(a=x["a"], b=x["b"], ours=x["ours_mm"], designer=x["designer_mm"]) for x in res["list"] if (x["a"], x["b"]) in SETS] if isinstance(res, dict) else []
final = dict(summary=summary, end_points=dict(ep), lanes_both_ends_ok=lanes_ok, lanes=sum(r["n"] for r in report),
             bundles=[{k: v for k, v in r.items() if k != "pins"} for r in report], side_by_side_list=sbs_all,
             sbs_sum_ours=round(sum(x["ours"] for x in sbs_all), 1), secs=round(time.time() - T0))
json.dump(final, open(OUT + "s1.json", "w"), indent=1, default=str)
print(json.dumps({k: final[k] for k in ("end_points", "lanes_both_ends_ok", "lanes", "sbs_sum_ours", "secs")}))

# ---- debug: where do clashes / pad hits come from (kind = lane L / fan F)
cc_ = collections.Counter()
for (i, j) in clash_pairs:
    if i < 0 or j < 0: cc_[("via", )] += 1; continue
    qi, qj = pieces[i], pieces[j]
    cc_[(("F" if qi["pin"] is not None else "L") + ("F" if qj["pin"] is not None else "L"), qi["layer"] == qj["layer"])] += 1
if os.environ.get("E472_DIAG"): print("clash kinds", dict(cc_))
tb = collections.Counter()
for r in report:
    if not r["laid"]: print("UNLAID", r["bundle"], r["tried"])
for i, q in enumerate(pieces):
    if "pad" in bad_piece[i] and q["pin"] is None: tb[q["net"]] += math.dist(q["a"], q["b"])
if os.environ.get("E472_DIAG"): print("lane padhit mm by net", {k: round(v, 1) for k, v in tb.items()})
json.dump([dict(i=i, j=j, qi=(pieces[i]["net"], pieces[i]["pin"] is not None, round(pieces[i]["a"][0], 1), round(pieces[i]["a"][1], 1)), qj=(pieces[j]["net"], pieces[j]["pin"] is not None, round(pieces[j]["a"][0], 1), round(pieces[j]["a"][1], 1))) for (i, j) in sorted(clash_pairs) if i >= 0 and j >= 0], open(OUT + "dbg_clash.json", "w"))
if os.environ.get("E472_DIAG"): exec(open("scripts/_e472_diag.py").read(), globals())
