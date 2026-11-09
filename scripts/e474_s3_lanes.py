# E474 s3 lane code, spliced after the designer-fan driver. E474_ROW3 = 1 (sub-ribbon block) | 2 (per wire + hug) | 3 (per wire plain)
import heapq as _hq3
_fan_p = [q for q in pieces if q["pin"] is not None]
_fan_v = [v for v in vias if v.get("pin") is not None and not v.get("lane")]
pieces = list(_fan_p); vias = list(_fan_v)
laid_pieces = list(_fan_p); laid_vias = list(_fan_v); approx = {}
_pk3 = lambda p: (p.GetParentFootprint().GetReference(), p.GetNumber())
_fe3 = collections.defaultdict(list)
for q in _fan_p: _fe3[_pk3(q["pin"])].append(q)
_ORA3 = {}
for f_ in json.load(open("runs/builder/e474/s1/designer/fans.json"))["fans"]:
    if f_["lane_layer"]: _ORA3[f_["net"]] = FL if f_["lane_layer"] == "F.Cu" else BL


def fan_end3(p, net):
    qs = _fe3.get(_pk3(p)); pc = pcen(p)
    if not qs:
        lays = [l for l in (FL, BL) if p.IsOnLayer(l)]
        l = _ORA3.get(net) if _ORA3.get(net) in lays else lays[0]
        return pc, l, False
    best = None
    for q in qs:
        for pt in (q["a"], q["b"]):
            d = math.dist(pt, pc)
            if best is None or d > best[0]: best = (d, pt, q["layer"])
    return best[1], best[2], True


def astar_cost3(fr, viaok, src, dst, la, lb, hop, hug):
    """as astar(), plus hug[layer] bool mask: a step into a hug cell costs 0.5 (heuristic scaled to stay admissible)"""
    hs = 0.5 if hug else 1.0
    goal = (lb, 1 if hop else 0, dst[0], dst[1]); start = (la, 0, src[0], src[1])
    if not fr[la][src] or not fr[lb][dst]: return None, "end cell blocked"
    if not hop:
        lab, _ = LABEL(fr[la], structure=np.ones((3, 3)))
        if lab[src] == 0 or lab[src] != lab[dst]: return None, "no corridor (cut off)"
    D = [(-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.4142), (-1, 1, 1.4142), (1, -1, 1.4142), (1, 1, 1.4142)]
    g0 = {start: 0.0}; par = {}
    pq = [(hs * math.hypot(dst[0] - src[0], dst[1] - src[1]), 0.0, start)]; pops = 0
    while pq:
        f, g, st = _hq3.heappop(pq)
        if g0.get(st, 1e18) < g - 1e-9: continue
        pops += 1
        if pops > 1500000: return None, "pop limit"
        if st == goal:
            path = [st]
            while st in par: st = par[st]; path.append(st)
            return [(p[0], p[2], p[3]) for p in path[::-1]], "ok"
        l, u, r, c = st
        if hop and u == 0 and viaok[r, c] and fr[BL if l == FL else FL][r, c] and l == la:
            nl = BL if l == FL else FL; ns = (nl, 1, r, c); ng = g + VIAPEN / mG
            if ng < g0.get(ns, 1e18):
                g0[ns] = ng; par[ns] = st; _hq3.heappush(pq, (ng + hs * math.hypot(dst[0] - r, dst[1] - c), ng, ns))
        F_ = fr[l]; H_ = hug[l] if hug else None
        for dr, dc, wt in D:
            nr, nc = r + dr, c + dc
            if 0 <= nr < mH and 0 <= nc < mW and F_[nr, nc]:
                ng = g + wt * (0.5 if (H_ is not None and H_[nr, nc]) else 1.0); ns = (l, u, nr, nc)
                if ng < g0.get(ns, 1e18):
                    g0[ns] = ng; par[ns] = st; _hq3.heappush(pq, (ng + hs * math.hypot(dst[0] - nr, dst[1] - nc), ng, ns))
    return None, "no path"


_own_cache = {}
def own_free(net, l):
    k = (net, l)
    if k not in _own_cache: _own_cache[k] = dist_mm(pad_edge_mask(l, {net})) > w / 2 + CLR
    return _own_cache[k]


def commit3(net, pts_by_layer, vps):
    for lay_, P in pts_by_layer:
        for p, q in zip(P, P[1:]):
            if math.dist(p, q) > 1e-6:
                d = dict(net=net, pin=None, layer=lay_, a=p, b=q, w=w); pieces.append(d); laid_pieces.append(d)
    for vp in vps:
        v = dict(net=net, pin=None, pos=vp); vias.append(v); laid_vias.append(v)


def lay_wire3(bb, i, hugsegs):
    net = bb["names"][i]; pa, pb = bb["pa"][i], bb["pb"][i]
    A, la, fa = fan_end3(pa, net); Bp, lb, fb = fan_end3(pb, net)
    hop = la != lb
    sb = dict(idx=-1, n=1)
    fr, sl, viaok, slx = obstacle_fields(sb, {net})
    fm = {l: slx[l] & own_free(net, l) for l in (FL, BL)}
    for l in (FL, BL):
        fm[l] = fm[l].copy()
        for P in (A, Bp):
            r, c = cell(*P)
            if inb(r, c): fm[l][max(r - 1, 0):r + 2, max(c - 1, 0):c + 2] = True
    hug = None
    if hugsegs:
        hug = {}
        for l in (FL, BL):
            sg = [s for s in hugsegs if s[2] == l]
            hug[l] = (dist_mm(raster_pts([(s[0], s[1]) for s in sg])) < pe + 0.12) if sg else np.zeros((mH, mW), bool)
    cp, why = astar_cost3(fm, viaok & fm[FL] & fm[BL], cell(*A), cell(*Bp), la, lb, hop, hug)
    if cp is None: return None, why
    pts = [(mx0 + c * mG, my0 + r * mG) for (_, r, c) in cp]; pts[0] = A; pts[-1] = Bp
    if hop:
        iv = next(k for k in range(len(cp) - 1) if cp[k][0] != cp[k + 1][0])
        P1 = dedupe(simp_checked(pts[:iv + 1], fm[la])); P2 = dedupe(simp_checked(pts[iv + 1:], fm[lb]))
        commit3(net, [(la, P1), (lb, P2)], [pts[iv]]); segs = [(a, b, la) for a, b in zip(P1, P1[1:])] + [(a, b, lb) for a, b in zip(P2, P2[1:])]
    else:
        P = dedupe(simp_checked(pts, fm[la])); commit3(net, [(la, P)], []); segs = [(a, b, la) for a, b in zip(P, P[1:])]
    return segs, "ok"


def lay_block3(bb, idx):
    """one sub-ribbon of wires idx (same fan-end layers), per-pin connectors from the designer fan ends. returns (ok, why)"""
    m = len(idx); names = {bb["names"][i] for i in idx}
    ends = {i: (fan_end3(bb["pa"][i], bb["names"][i]), fan_end3(bb["pb"][i], bb["names"][i])) for i in idx}
    if len({ends[i][0][1] for i in idx}) > 1 or len({ends[i][1][1] for i in idx}) > 1 or ends[idx[0]][0][1] != ends[idx[0]][1][1]: return False, "layers differ at ends"
    l = ends[idx[0]][0][1]
    CA = np.mean([ends[i][0][0] for i in idx], axis=0); CB = np.mean([ends[i][1][0] for i in idx], axis=0)
    u = (CB - CA) / (np.linalg.norm(CB - CA) + 1e-9); ln = np.array([-u[1], u[0]])
    ka = sorted(idx, key=lambda i: float((np.array(ends[i][0][0]) - CA) @ ln)); kb = sorted(idx, key=lambda i: float((np.array(ends[i][1][0]) - CB) @ ln))
    if ka != kb: return False, "order mirrored"
    rank = {i: k for k, i in enumerate(ka)}
    sb = dict(idx=-1, n=m); fr, sl, viaok, slx = obstacle_fields(sb, names)
    def pick(C, d):
        for t in np.arange(0.0, 8.01, 0.25):
            T = (C[0] + d[0] * t, C[1] + d[1] * t); r, c = cell(*T)
            if inb(r, c) and fr[l][r, c]: return T
        return None
    Ta = pick(CA, u); Tb = pick(CB, -u)
    if Ta is None or Tb is None: return False, "ribbon end blocked"
    cp = jump_astar(fr, viaok, Ta, Tb, l, l, False, (m - 1) * pe + 0.1)
    if cp is None: return False, "no path (block)"
    pts = [(x_, y_) for (_, x_, y_) in cp]; pts[0] = Ta; pts[-1] = Tb
    Q = dedupe(simp_checked(pts, fr[l])); Q, _t = chamfer(Q, (m - 1) * pe / 2)
    out = {}
    for i in idx:
        o = (rank[i] - (m - 1) / 2) * pe
        L1 = offset_lim(Q, o) if len(Q) > 1 else [Q[0]]
        PL = [ends[i][0][0]] + L1 + [ends[i][1][0]]
        lm = slx[l] & own_free(bb["names"][i], l)
        if not (los(lm, PL[0], PL[1]) and los(lm, PL[-2], PL[-1])): return False, "connector blocked"
        out[i] = dedupe(PL)
    for i in idx: commit3(bb["names"][i], [(l, out[i])], [])
    return True, "ok"


ROW3 = int(os.environ["E474_ROW3"])
_rep3 = []
for bi_ in sorted(range(len(B)), key=lambda k: B[k]["D"]):
    bb = B[bi_]; n = bb["n"]; t0 = time.time()
    CA = np.mean([fan_end3(bb["pa"][i], bb["names"][i])[0] for i in range(n)], axis=0); CB = np.mean([fan_end3(bb["pb"][i], bb["names"][i])[0] for i in range(n)], axis=0)
    u = (CB - CA) / (np.linalg.norm(CB - CA) + 1e-9); ln = np.array([-u[1], u[0]])
    order = sorted(range(n), key=lambda i: float((np.array(fan_end3(bb["pa"][i], bb["names"][i])[0]) - CA) @ ln))
    laid, fail = [], {}
    if ROW3 == 1:
        grp = collections.defaultdict(list)
        for i in order:
            grp[(fan_end3(bb["pa"][i], bb["names"][i])[1], fan_end3(bb["pb"][i], bb["names"][i])[1])].append(i)
        for k_, idx in sorted(grp.items(), key=lambda kv: -len(kv[1])):
            ok, why = lay_block3(bb, idx)
            if ok: laid += idx
            else:
                for i in idx: fail[bb["names"][i]] = why
    else:
        hs = []
        for i in order:
            segs, why = lay_wire3(bb, i, hs if ROW3 == 2 else None)
            if segs is None: fail[bb["names"][i]] = why
            else: laid.append(i); hs += segs
    _rep3.append(dict(bundle=bb["key"], n=n, laid=len(laid), fail=fail, secs=round(time.time() - t0)))
    print("S3", ROW3, bb["key"], "%d/%d" % (len(laid), n), fail, flush=True)
json.dump(_rep3, open("runs/builder/e474/s3/row%d_laid.json" % ROW3, "w"), indent=1, default=str)
report = [dict(bundle=r["bundle"], n=r["n"], laid=True, direct=False, end_a="ok", end_b="ok", layer="", ribbon_mm=0, vias=0, pins=[]) for r in _rep3]
