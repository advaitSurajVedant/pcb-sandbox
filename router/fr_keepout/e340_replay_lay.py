"""E340 (E340_ARM=R|F): lay a group's wires where each wire's proposed path is the designer's own wire for its net.
R: the whole designer path. F: the designer path only within FAN mm of each end pad; our grid search for the middle.
Every proposal goes through the lay's exact checks (C.valid: pads of other nets, wires already laid) in the lay's order; a wire
that fails any check is dropped and the failure is logged by C.valid (kind, depth, distance to the pin rows). No pcbnew calls.
Returns the dict wire_lay.lay_group returns, so lane_ribbon_lay's writer is reused."""
import heapq, math
import numpy as np
from scipy.ndimage import binary_dilation, label

FAN = 3.0
import json as _json, os as _os
PROPS = {}   # E344 arm P: {"x,y" of a pad: [[x, y], ...] path from the pad to the window edge}, from E344_PROPS (a json file)
if _os.environ.get("E344_PROPS"):
    PROPS = _json.load(open(_os.environ["E344_PROPS"]))


def _graph(segs, vias):
    nodes = {}
    def nid(x, y, L):
        k = (round(x / 0.02), round(y / 0.02), L)
        if k not in nodes:
            nodes[k] = len(nodes)
        return nodes[k]
    pos = {}
    edges = {}
    def add(a, b, w, tag):
        edges.setdefault(a, []).append((b, w, tag)); edges.setdefault(b, []).append((a, w, tag))
    for (x1, y1, x2, y2, L) in segs:
        a, b = nid(x1, y1, L), nid(x2, y2, L)
        pos[a] = (x1, y1, L); pos[b] = (x2, y2, L)
        if a != b:
            add(a, b, math.hypot(x2 - x1, y2 - y1), None)
    # vias join the two layers at the same spot (snap within 0.1 mm)
    for (vx, vy) in vias:
        by = {}
        for n_, (x, y, L) in pos.items():
            if math.hypot(x - vx, y - vy) < 0.1:
                by.setdefault(L, []).append(n_)
        Ls = list(by)
        for i in range(len(Ls)):
            for j in range(i + 1, len(Ls)):
                for a in by[Ls[i]]:
                    for b in by[Ls[j]]:
                        add(a, b, 0.5, (vx, vy))
    return pos, edges


def designer_path(segs, vias, P, Q, tol=0.3):
    """-> list of pieces [(pts, layer)] and via spots, or None. Shortest copper path between pad centres P and Q."""
    pos, edges = _graph(segs, vias)
    def near(pt):
        return [n_ for n_, (x, y, L) in pos.items() if math.hypot(x - pt[0], y - pt[1]) < tol]
    S, E = near(P), set(near(Q))
    if not S or not E:
        return None
    dist = {s: 0.0 for s in S}
    prev = {}
    pq = [(0.0, s) for s in S]
    heapq.heapify(pq)
    goal = None
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e18):
            continue
        if u in E:
            goal = u; break
        for (v, w, tag) in edges.get(u, []):
            if d + w < dist.get(v, 1e18):
                dist[v] = d + w; prev[v] = (u, tag); heapq.heappush(pq, (d + w, v))
    if goal is None:
        return None
    chain = [goal]
    tags = []
    while chain[-1] in prev:
        u, tag = prev[chain[-1]]
        chain.append(u); tags.append(tag)
    chain.reverse(); tags.reverse()
    pieces, vs = [], []
    cur = [(pos[chain[0]][0], pos[chain[0]][1])]
    L = pos[chain[0]][2]
    for k in range(1, len(chain)):
        x, y, L2 = pos[chain[k]]
        if L2 != L:
            pieces.append((cur, L)); vs.append(tags[k - 1])
            cur = [(x, y)]; L = L2
        else:
            cur.append((x, y))
    pieces.append((cur, L))
    out = []
    for pts, L in pieces:   # drop repeated points
        q = [pts[0]]
        for p in pts[1:]:
            if math.hypot(p[0] - q[-1][0], p[1] - q[-1][1]) > 1e-4:
                q.append(p)
        out.append((q, L))
    return out, vs


def _plain(C, uw, p, q, P, Q, pieces, arm):
    """each leg on its start pad's layer (through-hole: the layer most of the group's pads use); one via 1.5 mm from the end pad
    only if the end pad is on the other layer. R: designer's xy kept; S: straight [P, Q] for our search."""
    def lay(pd):
        f, b = pd.IsOnLayer(C.F_Cu), pd.IsOnLayer(C.B_Cu)
        return C.F_Cu if f and not b else C.B_Cu if b and not f else None
    cnt = {C.F_Cu: 0, C.B_Cu: 0}
    for u in uw:
        for pd in (u[2], u[3]):
            l_ = lay(pd)
            if l_ is not None:
                cnt[l_] += 1
    maj = C.F_Cu if cnt[C.F_Cu] >= cnt[C.B_Cu] else C.B_Cu
    L0 = lay(p) or maj
    L1 = lay(q) or L0
    if arm == "S":
        pts = [P, Q]
    else:
        pts = []
        for pp, _ in pieces:
            for x in pp:
                if not pts or math.hypot(x[0] - pts[-1][0], x[1] - pts[-1][1]) > 1e-4:
                    pts.append(x)
    if L0 == L1:
        return [(pts, L0)], []
    # split at the point 1.5 mm (path length) from Q
    acc, i = 0.0, len(pts) - 1
    while i > 0 and acc < 1.5:
        acc += math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); i -= 1
    if i == 0 or i == len(pts) - 1:
        i = max(1, len(pts) - 2) if len(pts) > 2 else None
    if i is None:   # two-point path: via at 1.5 mm from Q along it (or the midpoint if shorter)
        d = math.hypot(Q[0] - P[0], Q[1] - P[1]) or 1.0
        t = max(0.5, 1 - 1.5 / d) if d > 3 else 0.5
        v = (P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t)
        return [([P, v], L0), ([v, Q], L1)], [v]
    v = pts[i]
    return [(pts[:i + 1], L0), (pts[i:], L1)], [v]


def _dpath(C, uw, p, q, P, Q, segs, vias):
    """designer path, or (E369_INPUT=1) the input-only plain path: straight P-Q on the start pad's layer, one via row beside Q if the ends differ."""
    if _os.environ.get("E369_INPUT") == "1":
        return _plain(C, uw, p, q, P, Q, [], "S")
    return designer_path(segs, vias, P, Q) if segs else None


_LEGS = []
LEGK = [0]


def lay_group(C, DT, arm):
    G, w, clr, vd = C.G, C.w, C.clr, C.vd
    Ww = w + 2 * clr
    H, W = C.H, C.W
    uw = list(C.uw)
    RES = _os.environ.get("E360_RESERVE") == "1"
    FIX = _os.environ.get("E360_FIX") == "1"
    E360S = dict(legs=0, blocks=0, retries=0, retry_ok=0, last_rm=False)
    DONE_K = set()
    LANES = {}
    if RES:   # E360: outer edge inward; the straight pin-to-pin lanes of the wires not yet laid are kept free for each search
        from router.fr_keepout import e360_reserve as _e360
        _nx, _ny = -C.uy, C.ux
        _srt = sorted(range(len(uw)), key=lambda i_: (uw[i_][0][0] - C.cn[0]) * _nx + (uw[i_][0][1] - C.cn[1]) * _ny)
        uw = [uw[i_] for i_ in _e360.outer_in(_srt)]
        for j_, (ne_, fe_, p_, q_) in enumerate(uw):
            P_ = (C.tomm(p_.GetPosition().x), C.tomm(p_.GetPosition().y))
            Q_ = (C.tomm(q_.GetPosition().x), C.tomm(q_.GetPosition().y))
            ent_ = DT.get(p_.GetNetname(), {})
            sg_ = [x_ for x_ in ent_.get("seg", []) if x_[4] in (C.F_Cu, C.B_Cu)]
            dp_ = _dpath(C, uw, p_, q_, P_, Q_, sg_, ent_.get("via", []))
            ls_ = {L_ for _, L_ in dp_[0]} if dp_ else {C.F_Cu, C.B_Cu}
            cells_ = _e360.lane_cells(P_, Q_, G, C.ridx)
            LANES[j_] = {L_: cells_ for L_ in ls_}
    vc = vd + clr
    mg_pad = vd / 2 + clr - 0.03
    pad_boxes = []
    for pd in C.allpads:
        bb = pd.GetBoundingBox()
        pad_boxes.append((C.tomm(bb.GetLeft()) - mg_pad, C.tomm(bb.GetRight()) + mg_pad, C.tomm(bb.GetTop()) - mg_pad,
                          C.tomm(bb.GetBottom()) + mg_pad, pd.GetNetCode()))
    hq = int(math.ceil(w / 2 / G))
    Mg = {C.F_Cu: np.zeros((H, W), bool), C.B_Cu: np.zeros((H, W), bool)}
    gp = {C.F_Cu: [], C.B_Cu: []}
    vias_g = []
    fails = {}
    wires = []
    fol = tot = 0.0
    CUR_NET = [None]

    nfail = {}   # E346: net name -> why that net's wire was not laid (diagnostic only)

    def fail(r):
        fails[r] = fails.get(r, 0) + 1
        nfail[CUR_NET[0]] = r
        C.DBG.append("E340_" + r)

    MgN = {}   # E352: net -> {layer: mask} of this bundle's legs, so same-net copper can be told from other nets'
    SAMEPASS = _os.environ.get("E352_SAMEPASS") == "1"

    def paint(L, pts):
        mn = MgN.setdefault(CUR_NET[0], {C.F_Cu: np.zeros((H, W), bool), C.B_Cu: np.zeros((H, W), bool)})
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            m = max(2, int(math.hypot(x2 - x1, y2 - y1) / (G / 2)))
            for q in range(m + 1):
                i, j = C.ridx(x1 + (x2 - x1) * q / m, y1 + (y2 - y1) * q / m)
                Mg[L][max(i - hq, 0):i + hq + 1, max(j - hq, 0):j + hq + 1] = True
                mn[L][max(i - hq, 0):i + hq + 1, max(j - hq, 0):j + hq + 1] = True

    def mg_view(L, mode="all", win=None):
        """Mg for the current net: all | nosame (other nets' legs only) | noother (own net's legs only)."""
        i0, i1, j0, j1 = win if win else (0, H, 0, W)
        if mode == "all" and not SAMEPASS:
            return Mg[L][i0:i1, j0:j1]
        out = np.zeros((i1 - i0, j1 - j0), bool)
        for nn_, mm_ in MgN.items():
            if (nn_ == CUR_NET[0]) == (mode == "noother"):
                out |= mm_[L][i0:i1, j0:j1]
        return out

    def edge_ok(pts):
        for x, y in C.dense(pts):
            if min(math.hypot(x - pts[0][0], y - pts[0][1]), math.hypot(x - pts[-1][0], y - pts[-1][1])) < 1.5:
                continue
            i, j = C.ridx(x, y)
            if not (0 <= i < H and 0 <= j < W) or C.edge[i, j]:
                return False
        return True

    def search_leg(a, b, L, skip, gpts=None):
        if not RES:
            return _search_leg(a, b, L, skip, gpts, "")
        r_ = _search_leg(a, b, L, skip, gpts, "block")
        if r_ is None and E360S["last_rm"]:
            E360S["blocks"] += 1; E360S["retries"] += 1
            r_ = _search_leg(a, b, L, skip, gpts, "cost")
            if r_ is not None:
                E360S["retry_ok"] += 1
        if r_ is not None:
            E360S["legs"] += 1
        return r_

    def _search_leg(a, b, L, skip, gpts=None, mode=""):
        ia, ib = C.ridx(*a), C.ridx(*b)
        r = int(12.0 / G)
        i0, i1 = max(min(ia[0], ib[0]) - r, 0), min(max(ia[0], ib[0]) + r + 1, H)
        j0, j1 = max(min(ia[1], ib[1]) - r, 0), min(max(ia[1], ib[1]) + r + 1, W)
        RM = None
        if mode:
            RM = _e360.reserved_window([LANES[j][L] for j in range(len(uw)) if j not in DONE_K and j != LEGK[0] and L in LANES[j]
                                        and not (FIX and uw[j][2].GetNetname() == CUR_NET[0])],
                                       (i0, i1, j0, j1), hq + 1)
            if FIX:   # E360 fix: keep the leg's own end points clear of reserved lanes
                for (ci, cj) in (ia, ib):
                    RM[max(ci - i0 - 4, 0):max(ci - i0 + 5, 0), max(cj - j0 - 4, 0):max(cj - j0 + 5, 0)] = False
            E360S["last_rm"] = bool(RM.any())
            if mode == "block" and not E360S["last_rm"]:
                RM = None
        if C.E350:   # E350: pads as the exact distance (one clearance), the rest (edge, copper laid) as before
            ob = (C.edge | C.laid_masks[L])[i0:i1, j0:j1] | mg_view(L, 'nosame' if FIX else 'all', (i0, i1, j0, j1))
            if RM is not None and mode == "block":
                ob = ob | RM
            for (ci, cj) in (ia, ib):
                ob[max(ci - i0 - 3, 0):max(ci - i0 + 4, 0), max(cj - j0 - 3, 0):max(cj - j0 + 4, 0)] = False
            pf = C.pad_free(L, skip, 0.0, w / 2 + clr - 0.03 + float(_os.environ.get("E350_MARG", "0")), (i0, i1, j0, j1))[0]
            for (ci, cj) in (ia, ib):
                pf[max(ci - i0 - 1, 0):max(ci - i0 + 2, 0), max(cj - j0 - 1, 0):max(cj - j0 + 2, 0)] = True
            fr = [pf & ~binary_dilation(ob, structure=C.line_elem(d, Ww)) for d in range(8)]
        else:
            ob = (C.pad_mask(L, skip, clr) | C.edge | C.laid_masks[L])[i0:i1, j0:j1] | mg_view(L, 'nosame' if FIX else 'all', (i0, i1, j0, j1))
            if RM is not None and mode == "block":
                ob = ob | RM
            for (ci, cj) in (ia, ib):
                ob[max(ci - i0 - 3, 0):max(ci - i0 + 4, 0), max(cj - j0 - 3, 0):max(cj - j0 + 4, 0)] = False
            fr = [~binary_dilation(ob, structure=C.line_elem(d, Ww)) for d in range(8)]
        lab = label(np.any(fr, axis=0), structure=np.ones((3, 3), int))[0]
        gm = None
        if gpts:
            gm = np.zeros(ob.shape, bool)
            for (x1, y1), (x2, y2) in zip(gpts, gpts[1:]):
                m = max(2, int(math.hypot(x2 - x1, y2 - y1) / (G / 2)))
                for q in range(m + 1):
                    i, j = C.ridx(x1 + (x2 - x1) * q / m, y1 + (y2 - y1) * q / m)
                    if i0 <= i < i1 and j0 <= j < j1:
                        gm[i - i0, j - j0] = True
            gm = binary_dilation(gm, iterations=max(1, int(round(0.3 / G))))
        cand = C.search(ob, Ww, (ia[0] - i0, ia[1] - j0), (ib[0] - i0, ib[1] - j0), 0.5, fr, lab, gm, RM if mode == "cost" else None)
        if _os.environ.get("E348_LOG") and not (mode == "block" and E360S["last_rm"] and not cand):   # E360: diagnose once, after the cost retry
            import json as _j, sys as _s
            _lr = _s.modules.get("router.fr_keepout.lane_ribbon_lay") or _s.modules.get("lane_ribbon_lay") or _s.modules.get("__main__")
            _why = getattr(_lr, "SEARCH_WHY", [""])[0] if cand is None or not cand else "ok"
            _rt = {}
            import time as _t
            _t0 = _t.time()
            if not cand:   # E348: which blocker is the limit: retry with our earlier legs off / earlier groups' copper off / a 40 mm window / pads+edge only
                def _try(use_mg, use_laid, rr, WW=Ww, mgmode="all"):
                    r2 = int(rr / G)
                    a0, a1 = max(min(ia[0], ib[0]) - r2, 0), min(max(ia[0], ib[0]) + r2 + 1, H)
                    b0, b1 = max(min(ia[1], ib[1]) - r2, 0), min(max(ia[1], ib[1]) + r2 + 1, W)
                    win = (a0, a1, b0, b1)
                    m_ = C.edge if C.E350 else (C.pad_mask(L, skip, clr) | C.edge)   # E352: same exact pad test as the search
                    if use_laid:
                        m_ = m_ | C.laid_masks[L]
                    o2 = m_[a0:a1, b0:b1].copy()
                    if use_mg:
                        o2 = o2 | mg_view(L, mgmode, win)
                    for (ci, cj) in (ia, ib):
                        o2[max(ci - a0 - 3, 0):max(ci - a0 + 4, 0), max(cj - b0 - 3, 0):max(cj - b0 + 4, 0)] = False
                    if C.E350:
                        pf2 = C.pad_free(L, skip, 0.0, w / 2 + clr - 0.03 + float(_os.environ.get("E350_MARG", "0")), win)[0]
                        for (ci, cj) in (ia, ib):
                            pf2[max(ci - a0 - 1, 0):max(ci - a0 + 2, 0), max(cj - b0 - 1, 0):max(cj - b0 + 2, 0)] = True
                        f2 = [pf2 & ~binary_dilation(o2, structure=C.line_elem(d, WW)) for d in range(8)]
                    else:
                        f2 = [~binary_dilation(o2, structure=C.line_elem(d, WW)) for d in range(8)]
                    l2 = label(np.any(f2, axis=0), structure=np.ones((3, 3), int))[0]
                    return bool(C.search(o2, WW, (ia[0] - a0, ia[1] - b0), (ib[0] - a0, ib[1] - b0), 0.5, f2, l2, None))
                _rt = dict(noMg=_try(False, True, 12.0), noMgSame=_try(True, True, 12.0, mgmode='nosame'), noMgOther=_try(True, True, 12.0, mgmode='noother'), noLaid=_try(True, False, 12.0), big=_try(True, True, 40.0), bare=_try(False, False, 12.0), bare40=_try(False, False, 40.0), bareW=_try(False, False, 12.0, w), bareW_ml=_try(True, True, 12.0, w))
            if _lr is not None and hasattr(_lr, "T0"):
                _lr.T0 += _t.time() - _t0   # the diagnostic retries must not eat the run's 240 s clock
            _LEGS.append(dict(net=CUR_NET[0], k=LEGK[0], a=a, b=b, L=int(L), mm=math.hypot(a[0]-b[0], a[1]-b[1]), ok=bool(cand), why=_why if not cand else "ok", rt=_rt, pops=list(getattr(_lr, "POPS_INFO", [0, 0]))))
        if not cand:
            return None
        pts = [(C.X0 + (c[1] + j0) * G, C.Y0 + (c[0] + i0) * G) for c in cand]
        return [a] + pts[1:-1] + [b]

    def cut_ends(pts, P, Q):
        """head = leading points within FAN of P, tail = trailing points within FAN of Q (path indices)."""
        h = 0
        while h + 1 < len(pts) and math.hypot(pts[h + 1][0] - P[0], pts[h + 1][1] - P[1]) <= FAN:
            h += 1
        t = len(pts) - 1
        while t - 1 > h and math.hypot(pts[t - 1][0] - Q[0], pts[t - 1][1] - Q[1]) <= FAN:
            t -= 1
        return h, t

    RIB_BAD = [0, 0]
    RIB = {}   # E352: wire index -> (offset path, layer)
    RS = dict(n_wires=len(uw), cand=0, leader_ok=0, leader_fail=0, offset=0, fallback=0, join_fail=0, check_fail=0)

    def search_ribbon(a, b, L, skip, hs):
        """one leader path at the bundle's full width: pads by the exact test at spread hs, the rest dilated by Ww + 2 hs."""
        ia, ib = C.ridx(*a), C.ridx(*b)
        r = int(12.0 / G)
        i0, i1 = max(min(ia[0], ib[0]) - r, 0), min(max(ia[0], ib[0]) + r + 1, H)
        j0, j1 = max(min(ia[1], ib[1]) - r, 0), min(max(ia[1], ib[1]) + r + 1, W)
        Wl = Ww + 2 * hs
        ob = (C.edge | C.laid_masks[L])[i0:i1, j0:j1] | Mg[L][i0:i1, j0:j1]
        import time as _t4
        _q0 = _t4.time()
        pf = C.pad_free(L, skip, hs, w / 2 + clr - 0.03 + float(_os.environ.get("E350_MARG", "0")), (i0, i1, j0, j1))[0]
        RS['t_ldr_padfree'] = RS.get('t_ldr_padfree', 0) + _t4.time() - _q0
        rc = int((hs + 1.0) / G)
        for (ci, cj) in (ia, ib):
            ob[max(ci - i0 - rc, 0):max(ci - i0 + rc + 1, 0), max(cj - j0 - rc, 0):max(cj - j0 + rc + 1, 0)] = False
            pf[max(ci - i0 - rc, 0):max(ci - i0 + rc + 1, 0), max(cj - j0 - rc, 0):max(cj - j0 + rc + 1, 0)] = True
        if _os.environ.get("E352_SQ", "1") == "1":   # step 2: one separable square dilation (superset of every direction's), not 8 line dilations
            kk = max(1, int(round(Wl / G)))
            blk = binary_dilation(binary_dilation(ob, structure=np.ones((1, kk), bool)), structure=np.ones((kk, 1), bool))
            fr = [pf * (~blk)] * 8
        else:
            fr = [pf & ~binary_dilation(ob, structure=C.line_elem(d, Wl)) for d in range(8)]
        lab = label(np.any(fr, axis=0), structure=np.ones((3, 3), int))[0]
        RS['t_ldr_prep'] = RS.get('t_ldr_prep', 0) + _t4.time() - _q0
        _q1 = _t4.time()
        import sys as _sy
        _lm = _sy.modules[C.search.__module__]
        _mp = _lm.MAX_POPS
        _lm.MAX_POPS = int(_os.environ.get("E352_LEADER_POPS", "40000"))   # step 2: a leader costs at most ~a tenth of a full search
        try:
            cand = C.search(ob, Wl, (ia[0] - i0, ia[1] - j0), (ib[0] - i0, ib[1] - j0), 0.5, fr, lab, None)
        finally:
            _lm.MAX_POPS = _mp
            RS['t_ldr_search'] = RS.get('t_ldr_search', 0) + _t4.time() - _q1
        if not cand:
            return None
        pts = [(C.X0 + (c[1] + j0) * G, C.Y0 + (c[0] + i0) * G) for c in cand]
        return [a] + pts[1:-1] + [b]

    if arm == "S" and _os.environ.get("E352_RIBBON") == "1":
        info = {}
        for k, (ne, fe, p, q) in enumerate(uw):
            ent = DT.get(p.GetNetname(), {})
            segs = [s_ for s_ in ent.get("seg", []) if s_[4] in (C.F_Cu, C.B_Cu)]
            P = (C.tomm(p.GetPosition().x), C.tomm(p.GetPosition().y))
            Q = (C.tomm(q.GetPosition().x), C.tomm(q.GetPosition().y))
            dp = _dpath(C, uw, p, q, P, Q, segs, ent.get("via", []))
            if dp is None or len(dp[0]) != 1:
                continue
            pts, L = dp[0][0]
            h, t = cut_ends(pts, P, Q)
            if t - h < 1:
                continue
            info[k] = (pts[h], pts[t], L, p.GetNetCode())
        byL = {}
        for k, v in info.items():
            byL.setdefault(v[2], []).append(k)
        if byL:
            L = max(byL, key=lambda x: len(byL[x]))
            ks = byL[L]
            RS["cand"] = len(ks)
            if len(ks) >= 3:
                a = (sum(info[k][0][0] for k in ks) / len(ks), sum(info[k][0][1] for k in ks) / len(ks))
                b = (sum(info[k][1][0] for k in ks) / len(ks), sum(info[k][1][1] for k in ks) / len(ks))
                pe_ = C.pe
                hs = (len(ks) - 1) * pe_ / 2
                import time as _t3
                _t0 = _t3.time()
                lead = search_ribbon(a, b, L, {info[k][3] for k in ks}, hs)
                RS['t_leader'] = RS.get('t_leader', 0) + _t3.time() - _t0
                if lead is None or len(lead) < 2:
                    RS["leader_fail"] = 1
                else:
                    RS["leader_ok"] = 1
                    (x1, y1), (x2, y2) = lead[0], lead[1]
                    ln = math.hypot(x2 - x1, y2 - y1) or 1e-9
                    nx, ny = -(y2 - y1) / ln, (x2 - x1) / ln
                    ks.sort(key=lambda k: (info[k][0][0] - a[0]) * nx + (info[k][0][1] - a[1]) * ny)
                    for r_, k in enumerate(ks):
                        RIB[k] = (C.offset_pts(lead, (r_ - (len(ks) - 1) / 2) * pe_), L)

    RIBV = {}   # E353: wire index -> (first part, second part, via, L1, L2): the ribbon changes layer as a group through one via row
    if arm == "S" and _os.environ.get("E352_RIBBON") == "1" and _os.environ.get("E353_ARM") in ("D", "P"):
        import sys as _sy3
        _lm3 = _sy3.modules[C.search.__module__]
        infoV = {}
        for k, (ne, fe, p, q) in enumerate(uw):
            ent = DT.get(p.GetNetname(), {})
            segs = [s_ for s_ in ent.get("seg", []) if s_[4] in (C.F_Cu, C.B_Cu)]
            P = (C.tomm(p.GetPosition().x), C.tomm(p.GetPosition().y))
            Q = (C.tomm(q.GetPosition().x), C.tomm(q.GetPosition().y))
            dp = _dpath(C, uw, p, q, P, Q, segs, ent.get("via", []))
            if dp is None or len(dp[0]) != 2 or len(dp[1]) != 1:
                continue
            (pa, La), (pb, Lb) = dp[0]
            if La == Lb:
                continue
            h, _ = cut_ends(pa, P, Q)
            _, t = cut_ends(pb, P, Q)
            infoV[k] = (pa[h], pb[t], (La, Lb), p.GetNetCode(), dp[1][0])
        RS["cand_v"] = len(infoV)
        byV = {}
        for k, v in infoV.items():
            byV.setdefault(v[2], []).append(k)
        if byV:
            LL = max(byV, key=lambda x: len(byV[x]))
            ks = byV[LL]
            RS["cand_v"] = len(ks)
            if len(ks) >= 3:
                a = (sum(infoV[k][0][0] for k in ks) / len(ks), sum(infoV[k][0][1] for k in ks) / len(ks))
                b = (sum(infoV[k][1][0] for k in ks) / len(ks), sum(infoV[k][1][1] for k in ks) / len(ks))
                hs = (len(ks) - 1) * C.pe / 2
                lead = search_ribbon(a, b, LL[0], {infoV[k][3] for k in ks}, hs)
                if lead is None or len(lead) < 2:
                    RS["v_leader_fail"] = 1
                else:
                    lead = C.simplify(lead, 0.1)   # grid path -> straight stretches, the row needs one
                    (x1, y1), (x2, y2) = lead[0], lead[1]
                    ln = math.hypot(x2 - x1, y2 - y1) or 1e-9
                    nx, ny = -(y2 - y1) / ln, (x2 - x1) / ln
                    ks.sort(key=lambda k: (infoV[k][0][0] - a[0]) * nx + (infoV[k][0][1] - a[1]) * ny)
                    polys = [C.offset_pts(lead, (r_ - (len(ks) - 1) / 2) * C.pe) for r_ in range(len(ks))]
                    tot_ = [0.0]
                    for u_, v_ in zip(lead, lead[1:]):
                        tot_.append(tot_[-1] + math.hypot(v_[0] - u_[0], v_[1] - u_[1]))
                    target = None
                    if _os.environ.get("E353_ARM") == "D":   # designer's via row: median projection of its vias on the leader, as a fraction
                        fr_ = []
                        for k in ks:
                            vx, vy = infoV[k][4][0], infoV[k][4][1]
                            bd, bf = 1e9, 0.5
                            for i_ in range(len(lead) - 1):
                                (ax_, ay_), (bx_, by_) = lead[i_], lead[i_ + 1]
                                dx_, dy_ = bx_ - ax_, by_ - ay_
                                l2 = dx_ * dx_ + dy_ * dy_ or 1e-9
                                tt = min(max(((vx - ax_) * dx_ + (vy - ay_) * dy_) / l2, 0.0), 1.0)
                                d_ = math.hypot(ax_ + tt * dx_ - vx, ay_ + tt * dy_ - vy)
                                if d_ < bd:
                                    bd, bf = d_, (tot_[i_] + tt * math.sqrt(l2)) / (tot_[-1] or 1e-9)
                            fr_.append(bf)
                        fr_.sort()
                        target = fr_[len(fr_) // 2]
                        RS["v_target"] = round(target, 3)
                    skipV = {infoV[k][3] for k in ks}
                    C.CUR_OWN[:] = []
                    accV = {LL[0]: list(C.accepted.get(LL[0], [])) + gp[LL[0]], LL[1]: list(C.accepted.get(LL[1], [])) + gp[LL[1]]}
                    first, second, vias_r, rinfo = _lm3.row_split(polys, lead, len(ks), C.pe, w, clr, vd, C.allpads, skipV, C.valid, LL[0], LL[1], accV, target)
                    if first is None:
                        RS["v_row_fail"] = str(rinfo)[:40]
                    else:
                        RS["v_row_ok"] = 1
                        RS["v_frac"] = rinfo["frac"]
                        for r_, k in enumerate(ks):
                            RIBV[k] = (first[r_], second[r_], vias_r[r_], LL[0], LL[1])
        RS["v_wires"] = len(RIBV)
    RS["v_offset"] = 0

    for k, (ne, fe, p, q) in enumerate(uw):
        net = p.GetNetname()
        CUR_NET[0] = net
        LEGK[0] = k
        DONE_K.update(range(k))
        ent = DT.get(net, {})
        segs = [s for s in ent.get("seg", []) if s[4] in (C.F_Cu, C.B_Cu)]
        P = (C.tomm(p.GetPosition().x), C.tomm(p.GetPosition().y))
        Q = (C.tomm(q.GetPosition().x), C.tomm(q.GetPosition().y))
        dp = _dpath(C, uw, p, q, P, Q, segs, ent.get("via", []))
        if dp is None:
            fail("nodesign"); continue
        pieces, vs = dp
        if _os.environ.get("E349_PLAIN") == "1":   # E349: plain layer rule instead of the designer's layers and via spots
            pieces, vs = _plain(C, uw, p, q, P, Q, pieces, arm)
        rib_done = False
        if k in RIB:   # E352 step 2: this wire as an offset of the bundle's leader; pin-row fan built geometrically, search only if the fan fails
            import time as _tm
            off, Lr = RIB[k]
            skip_r = {p.GetNetCode()}
            acc_r = lambda: {Lr: list(C.accepted.get(Lr, [])) + gp[Lr]}
            def _ok(pp):
                C.CUR_OWN[:] = []
                return len(pp) < 2 or (C.valid([pp], Lr, skip_r, w, clr, acc_r()) and edge_ok(pp))
            def _ok_s(pp):   # strict: the check's own 0.03 mm tolerance is closed, for wires with a taper (KiCad flagged those at 0.16 of 0.19)
                C.CUR_OWN[:] = []
                return len(pp) < 2 or (C.valid([pp], Lr, skip_r, w, clr + 0.03, acc_r()) and edge_ok(pp))
            def _fan(A, B):
                if math.hypot(A[0] - B[0], A[1] - B[1]) <= 2 * G:
                    return [A, B]
                dx, dy = B[0] - A[0], B[1] - A[1]
                m_ = min(abs(dx), abs(dy))
                cs = [[A, B], [A, (B[0], A[1]), B], [A, (A[0], B[1]), B],
                      [A, (A[0] + math.copysign(m_, dx), A[1] + math.copysign(m_, dy)), B]]
                for c_ in cs:
                    if _ok(c_):
                        return c_
                return None
            tapered_ = False
            t0 = _tm.time()
            j1 = _fan(P, off[0]); j2 = _fan(off[-1], Q)
            if _os.environ.get("E352_TAPER", "1") == "1" and (j1 is None or j2 is None):   # step 3: leave the pin straight at the pin pitch, converge at 45 deg to the offset further along
                def _cut(pl, u):   # point at arc length u from the start of pl, and pl after it
                    acc = 0.0
                    for i_ in range(len(pl) - 1):
                        sl = math.hypot(pl[i_ + 1][0] - pl[i_][0], pl[i_ + 1][1] - pl[i_][1])
                        if acc + sl >= u and sl > 1e-9:
                            f_ = (u - acc) / sl
                            return (pl[i_][0] + f_ * (pl[i_ + 1][0] - pl[i_][0]), pl[i_][1] + f_ * (pl[i_ + 1][1] - pl[i_][1])), [None] + pl[i_ + 1:]
                        acc += sl
                    return None, None
                def _taper(A, pl):
                    d0 = (pl[1][0] - pl[0][0], pl[1][1] - pl[0][1]); nr = math.hypot(*d0) or 1e-9
                    d0 = (d0[0] / nr, d0[1] / nr)
                    for u in (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0):
                        Bu, rest = _cut(pl, u)
                        if Bu is None:
                            break
                        for s_ in (1.0, 1.5, 2.0, 0.5, 3.0):
                            if s_ > u + 1.0:
                                continue
                            A2 = (A[0] + s_ * d0[0], A[1] + s_ * d0[1])
                            dx, dy = Bu[0] - A2[0], Bu[1] - A2[1]
                            m_ = min(abs(dx), abs(dy))
                            cs = [[A, A2, Bu], [A, A2, (A2[0] + math.copysign(m_, dx), A2[1] + math.copysign(m_, dy)), Bu]]
                            for c_ in cs:
                                if _ok_s(c_):
                                    return c_, [Bu] + rest[1:]
                    return None, None
                if j1 is None:
                    h_, o2 = _taper(P, off)
                    if h_ is not None:
                        j1, off = h_, o2; tapered_ = True
                        RS["taper_head"] = RS.get("taper_head", 0) + 1
                if j2 is None and len(off) >= 2:
                    t_, o2 = _taper(Q, off[::-1])
                    if t_ is not None:
                        j2, off = t_[::-1], o2[::-1]; tapered_ = True
                        RS["taper_tail"] = RS.get("taper_tail", 0) + 1
            RS["t_fan"] = RS.get("t_fan", 0) + _tm.time() - t0
            t0 = _tm.time()
            if j1 is None and RIB_BAD[0] < 3:
                j1 = search_leg(P, off[0], Lr, skip_r)
            if j2 is None and RIB_BAD[0] < 3:
                j2 = search_leg(off[-1], Q, Lr, skip_r)
            RS["t_join"] = RS.get("t_join", 0) + _tm.time() - t0
            if j1 is None or j2 is None:
                RS["join_fail"] += 1
                RS["jf_head" if j1 is None else "jf_tail"] = RS.get("jf_head" if j1 is None else "jf_tail", 0) + 1
            else:
                rpts = j1 + off[1:] + j2[1:]
                t0 = _tm.time()
                good_r = _ok_s(rpts)
                RS["t_check"] = RS.get("t_check", 0) + _tm.time() - t0
                if good_r:
                    pieces, vs, rib_done = [(rpts, Lr)], [], True
                    RS["offset"] += 1
                    RIB_BAD[1] += 1
                else:
                    RS["check_fail"] += 1
                    n1 = len(j1)
                    if not edge_ok(rpts):
                        pl = "edge"
                    else:
                        pl = "head" if not _ok(j1) else ("tail" if not _ok(j2) else "middle")
                        C.CUR_OWN[:] = []
                        pad_only = C.valid([off], Lr, skip_r, w, clr, {Lr: []})
                        pl += "_copper" if pad_only else "_pad"
                    RS["cf_" + pl] = RS.get("cf_" + pl, 0) + 1
            if not rib_done:
                RS["fallback"] += 1
                RIB_BAD[0] += 1
                if RIB_BAD[0] >= 3 and RIB_BAD[1] == 0:
                    RIB.clear()   # cap: a ribbon that fails 3 times with no success stops costing time
        if k in RIBV and not rib_done:   # E353: ribbon with a via row; head fan on the first layer, tail fan on the second
            f_, s_, v_, L1_, L2_ = RIBV[k]
            def _okL(pp, LL_):
                C.CUR_OWN[:] = []
                return len(pp) < 2 or (C.valid([pp], LL_, {p.GetNetCode()}, w, clr, {LL_: list(C.accepted.get(LL_, [])) + gp[LL_]}) and edge_ok(pp))
            def _fanL(A, B, LL_):
                if math.hypot(A[0] - B[0], A[1] - B[1]) <= 2 * G:
                    return [A, B]
                dx, dy = B[0] - A[0], B[1] - A[1]
                m_ = min(abs(dx), abs(dy))
                for c_ in ([A, B], [A, (B[0], A[1]), B], [A, (A[0], B[1]), B], [A, (A[0] + math.copysign(m_, dx), A[1] + math.copysign(m_, dy)), B]):
                    if _okL(c_, LL_):
                        return c_
                return None
            j1 = _fanL(P, f_[0], L1_); j2 = _fanL(s_[-1], Q, L2_)
            if j1 is not None and j2 is not None:
                pieces, vs, rib_done = [(j1 + f_[1:], L1_), (s_[:-1] + j2, L2_)], [v_], True
                if len(pieces[1][0]) and math.hypot(s_[0][0] - v_[0], s_[0][1] - v_[1]) > 1e-6:
                    pieces[1] = ([v_] + pieces[1][0], L2_)
                RS["v_offset"] += 1
        if not rib_done and len(pieces) > 2 and _os.environ.get("E346_MULTIVIA") != "1":
            fail("multivia"); continue
        skip = {p.GetNetCode()}
        if arm == "P" and len(pieces) > 2:
            pass  # E346 multivia: designer pieces laid as they are
        elif arm == "P":
            # E344: fan-out head/tail from proposals (rule or model, board coordinates); layer and vias as the designer's; our search between
            def prop(pt):
                return PROPS.get("%.2f,%.2f" % (pt[0], pt[1]))
            hd, tl = prop(P), prop(Q)
            hd = [tuple(c) for c in hd] if hd else [P]
            tl = [tuple(c) for c in reversed(tl)] if tl else [Q]
            def span(a, b, L):
                if math.hypot(a[0] - b[0], a[1] - b[1]) <= 2 * G:
                    return [a, b]
                return search_leg(a, b, L, skip)
            if len(pieces) == 1:
                L = pieces[0][1]
                mid = span(hd[-1], tl[0], L)
                if mid is None:
                    fail("P_nosearch"); continue
                new = [(hd[:-1] + mid + tl[1:], L)]
            else:
                (pa, La), (pb, Lb) = pieces
                v = vs[0]
                m1, m2 = span(hd[-1], v, La), span(v, tl[0], Lb)
                if m1 is None or m2 is None:
                    fail("P_nosearch"); continue
                new = [(hd[:-1] + m1, La), (m2 + tl[1:], Lb)]
            pieces = new
        if arm == "S" and not rib_done:   # E347: our own search leg by leg between the designer's via spots on the designer's layers; guide per E347_GUIDE
            gmode = _os.environ.get("E347_GUIDE", "none")
            wps = [P] + [tuple(v) for v in vs] + [Q]
            new = []
            for li, (dpts, L) in enumerate(pieces):
                a, b = wps[li], wps[li + 1]
                gp_ = None
                if gmode == "designer":
                    gp_ = dpts
                elif gmode == "line":
                    gp_ = [a, b]
                    def hits(seg):
                        for u_, v_ in zip(seg, seg[1:]):
                            for t in range(21):
                                x_ = u_[0] + (v_[0] - u_[0]) * t / 20
                                y_ = u_[1] + (v_[1] - u_[1]) * t / 20
                                if any(nc_ != p.GetNetCode() and l_ < x_ < r_ and t_ < y_ < b_ for (l_, r_, t_, b_, nc_) in pad_boxes):
                                    return True
                        return False
                    if hits([a, b]):
                        for c_ in ((a[0], b[1]), (b[0], a[1])):
                            if not hits([a, c_, b]):
                                gp_ = [a, c_, b]; break
                if math.hypot(a[0] - b[0], a[1] - b[1]) <= 2 * G:
                    leg = [a, b]
                else:
                    leg = search_leg(a, b, L, skip, gp_)
                if leg is None:
                    if _os.environ.get("E356_LOG") and _LEGS and len(dpts) >= 2:   # E356: does the designer's path for this leg fit, empty board vs copper laid so far?
                        try:
                            _acc0 = {L: []}
                            C.CUR_OWN[:] = []
                            _a_ok = bool(C.valid([dpts], L, skip, w, clr, _acc0)) and edge_ok(dpts)
                            C.CUR_OWN[:] = []
                            _b_ok = bool(C.valid([dpts], L, skip, w, clr, {L: list(C.accepted.get(L, [])) + gp[L]})) and edge_ok(dpts)
                            _r = 12.0
                            _out = any(not (min(a[0], b[0]) - _r <= x_ <= max(a[0], b[0]) + _r and min(a[1], b[1]) - _r <= y_ <= max(a[1], b[1]) + _r) for x_, y_ in dpts)
                            _sl = 9e9
                            for x_, y_ in C.dense(dpts):
                                for (l_, r_, t_, b2_, nc_) in pad_boxes:
                                    if nc_ == p.GetNetCode():
                                        continue
                                    dx_ = max(l_ - x_, 0, x_ - r_); dy_ = max(t_ - y_, 0, y_ - b2_)
                                    d_ = math.hypot(dx_, dy_)
                                    if d_ < _sl:
                                        _sl = d_
                            _LEGS[-1]["d356"] = dict(a_ok=_a_ok, b_ok=_b_ok, out=bool(_out), slack=round(_sl - (w / 2 + clr), 3), G=G, n=len(dpts), dmm=round(sum(math.hypot(q[0] - o[0], q[1] - o[1]) for o, q in zip(dpts, dpts[1:])), 2))
                        except Exception as e_:
                            _LEGS[-1]["d356"] = dict(err=str(e_)[:80])
                    break
                new.append((leg, L))
            if len(new) < len(pieces):
                fail("S_nosearch"); continue
            pieces = new
        if arm == "F":
            new = []
            ok = True
            if len(pieces) == 1:
                pts, L = pieces[0]
                h, t = cut_ends(pts, P, Q)
                if t - h < 2:
                    new = [(pts, L)]
                else:
                    mid = search_leg(pts[h], pts[t], L, skip)
                    if mid is None:
                        fail("F_nosearch"); continue
                    new = [(pts[:h] + mid + pts[t:], L)]
            else:
                (pa, La), (pb, Lb) = pieces
                v = vs[0]
                h, _ = cut_ends(pa, P, Q)
                _, t = cut_ends(pb, P, Q)
                legs = []
                m1 = search_leg(pa[h], v, La, skip) if math.hypot(pa[h][0] - v[0], pa[h][1] - v[1]) > 2 * G else [pa[h], v]
                m2 = search_leg(v, pb[t], Lb, skip) if math.hypot(pb[t][0] - v[0], pb[t][1] - v[1]) > 2 * G else [v, pb[t]]
                if m1 is None or m2 is None:
                    fail("F_nosearch"); continue
                new = [(pa[:h] + m1, La), (m2 + pb[t + 1:], Lb)] if True else None
                # head of the first piece up to h, then the leg to the via; second piece from the via, then the tail
            pieces = new
        # exact checks, piece by piece, then the via
        good = True
        for pts, L in pieces:
            if len(pts) < 2:
                continue
            acc = {L: list(C.accepted.get(L, [])) + gp[L]}
            C.CUR_OWN[:] = []
            if not C.valid([pts], L, skip, w, clr, acc):
                good = False; nfail[net] = "valid"; break
            if not edge_ok(pts):
                C.DBG.append("edge"); fails["edge"] = fails.get("edge", 0) + 1; nfail[net] = "edge"
                good = False; break
        for v in (vs if good else []):
            if any(nc_ != p.GetNetCode() and l_ < v[0] < r_ and t_ < v[1] < b_ for (l_, r_, t_, b_, nc_) in pad_boxes):
                fail("via_pad"); good = False; break
            elif any(math.hypot(v[0] - v2[0], v[1] - v2[1]) < vc - 0.03 for v2 in vias_g):
                fail("via_via"); good = False; break
        if not good:
            continue
        L1 = pieces[0][1]
        wd = dict(k=k, pts=pieces[0][0], layer=L1, pts2=None, layer2=None, via=None)
        if len(pieces) >= 2:
            wd.update(pts2=pieces[1][0], layer2=pieces[1][1], via=vs[0])
            vias_g.extend(vs)
        if len(pieces) > 2:
            wd["more"] = [(pieces[i][0], pieces[i][1], vs[i - 1]) for i in range(2, len(pieces))]
        for pts, L in pieces:
            gp[L].append(pts); paint(L, pts)
        wires.append(wd)
        tot += sum(math.hypot(b[0] - a[0], b[1] - a[1]) for pts, _ in pieces for a, b in zip(pts, pts[1:]))
    if _os.environ.get("E348_LOG"):
        import json as _j
        import sys as _s2
        _fo = open(_os.path.join(_os.path.dirname(_os.path.abspath(_s2.argv[1])), "legs348.jsonl"), "a")
        _pp = [[u[2].GetNetname(), [C.tomm(u[2].GetPosition().x), C.tomm(u[2].GetPosition().y)], [C.tomm(u[3].GetPosition().x), C.tomm(u[3].GetPosition().y)]] for u in uw]
        _fo.write(_j.dumps(dict(kind="legs", rib=RS, legs=_LEGS, nfail=nfail, pins=_pp, laid_k=[w_["k"] for w_ in wires])) + "\n"); _fo.close(); _LEGS.clear()
    if RES:
        E360S.pop('last_rm', None); E360S['wires_laid'] = len(wires); E360S['wires'] = len(uw)
    return dict(uw=uw, wires=wires, fol_mm=0.0, tot_mm=tot, kind="e340" + arm, allfails=fails, net_fail=nfail, e360=E360S if RES else None)
