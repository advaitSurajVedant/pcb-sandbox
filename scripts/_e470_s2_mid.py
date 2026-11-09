STUBS = (1.5, 2.5, 4.0, 6.0, 8.0)
laid = {FL: np.zeros((H, W), bool), BL: np.zeros((H, W), bool)}
pieces, vias, report = [], [], []
netcode = {}
DSIDE = {}
try:
    for o in json.load(open(OUT + "s2_step0.json")):
        DSIDE[(o["bundle"], o["end"])] = o["sides"]
except Exception:
    pass


def grid_rect(ax, a0, a1, l0, l1):
    """bool mask of the rectangle: axis coord in [a0,a1], lateral coord in [l0,l1]"""
    a0, a1 = min(a0, a1), max(a0, a1); l0, l1 = min(l0, l1), max(l0, l1)
    xr = (a0, a1) if ax == 0 else (l0, l1); yr = (a0, a1) if ax == 1 else (l0, l1)
    m = np.zeros((H, W), bool)
    i0, j0 = ridx(xr[0], yr[0]); i1, j1 = ridx(xr[1], yr[1])
    m[max(i0, 0):max(i1 + 1, 0), max(j0, 0):max(j1 + 1, 0)] = True
    return m


def th_group(pins): return all(pin_layer(p) is None for p in pins)


def group_F(pins, pcs_, ax, sg, lay, nlanes):
    """axis depth from the outer pin centre to the lane start for a (joint) pin group"""
    n = len(pins); lat = 1 - ax
    th = th_group(pins)
    pls = [pin_layer(p) for p in pins]
    anyvia = any(q is not None and q != lay for q in pls)
    half = max(max(mm(p.GetSize().x), mm(p.GetSize().y)) / 2 for p in pins)
    lat_s = sorted(pc[lat] for pc in pcs_)
    ctr = sum(lat_s) / n
    if anyvia:
        t = []
        for v in lat_s:
            if t and v < t[-1] + VP: v = t[-1] + VP
            t.append(v)
        sh = (sum(lat_s) - sum(t)) / n; t = [v + sh for v in t]
    else: t = lat_s
    fan1 = max(abs(a_ - b_) for a_, b_ in zip(t, lat_s)) if anyvia else 0.0
    # lane spread: worst case pins' lateral distance to the nearest lane of a ribbon of nlanes centred anywhere in the group
    lw = (nlanes - 1) * pe / 2
    fan2 = max(0.0, max(abs(v - ctr) for v in t) - lw) if False else max(abs(v - ctr) for v in t)
    if th: return fan2 + 0.4
    s0 = half + CLR + (VD / 2 if anyvia else TW / 2) + 0.05
    return s0 + fan1 + (VD / 2 + CLR if anyvia else 0) + fan2 + 0.4


def fan_geom2(pins, nets, pcs_, lanepts, lays, ax, sg, F):
    """joint fan for one pin group: pins with per-pin lane layer lays and lane start points lanepts (axis coord = A0+sg*F)."""
    mk = lambda a_, l_: (a_, l_) if ax == 0 else (l_, a_)
    lat = 1 - ax
    n = len(pins)
    pls = [pin_layer(p) for p in pins]
    out, vs = [], []
    if th_group(pins):
        for i in range(n):
            out.append(dict(net=nets[i], pin=pins[i], layer=lays[i], a=pcs_[i], b=lanepts[i], w=TW))
        return [q for q in out if math.dist(q["a"], q["b"]) > 1e-6], vs
    via = [pls[i] != lays[i] for i in range(n)]
    anyvia = any(via)
    half = [max(mm(pins[i].GetSize().x), mm(pins[i].GetSize().y)) / 2 for i in range(n)]
    base = [pcs_[i][ax] for i in range(n)]
    A0 = max(sg * b_ for b_ in base) * sg
    s0 = max(half) + CLR + (VD / 2 if anyvia else TW / 2) + 0.05
    sa_ax = A0 + sg * s0
    order = sorted(range(n), key=lambda i: lanepts[i][lat])
    tgt = {}
    if anyvia:
        t = []
        for i in order:
            v = pcs_[i][lat]
            if t and v < t[-1] + VP: v = t[-1] + VP
            t.append(v)
        sh = (sum(pcs_[i][lat] for i in order) - sum(t)) / n
        for i, v in zip(order, t): tgt[i] = v + sh
    fan1 = max(abs(tgt[i] - pcs_[i][lat]) for i in range(n)) if anyvia else 0.0
    for i in range(n):
        pc = pcs_[i]; Lp = lanepts[i]; pl = pls[i]; lay = lays[i]
        sa = mk(sa_ax, pc[lat])
        add = lambda l_, a_, b_, wd=TW: out.append(dict(net=nets[i], pin=pins[i], layer=l_, a=a_, b=b_, w=wd))
        add(pl, pc, sa)
        if via[i]:
            va = mk(sa_ax + sg * fan1, tgt[i])
            lt = abs(tgt[i] - pc[lat]); p1 = mk(sa_ax + sg * lt, tgt[i])
            add(pl, sa, p1); add(pl, p1, va)
            vs.append(dict(net=nets[i], pin=pins[i], pos=va))
            lm = mk(va[ax] + sg * (VD / 2 + CLR), tgt[i])
            add(lay, va, lm)
            cur, cl = lm, tgt[i]
        else:
            cur, cl = sa, pc[lat]
        lt = abs(Lp[lat] - cl)
        avail = abs(Lp[ax] - cur[ax])
        p2 = mk(cur[ax] + sg * min(lt, avail), Lp[lat])
        if math.dist(cur, p2) > 1e-6: add(lay, cur, p2)
        if math.dist(p2, Lp) > 1e-6: add(lay, p2, Lp)
    return [q for q in out if math.dist(q["a"], q["b"]) > 1e-6], vs


# ---------- groups: one per pin row of a part (shared by all the bundles that use it)
def pcen(p): return (mm(p.GetPosition().x), mm(p.GetPosition().y))


B = []
for b in bund:
    pa = [pad_at(*e) for e in b["ends_a"]]; pb = [pad_at(*e) for e in b["ends_b"]]
    B.append(dict(key=b["a"] + "-" + b["b"], pa=pa, pb=pb, n=len(pa)))
groups = {}      # gk -> dict(pins, ax, ref)
for bi_, bb in enumerate(B):
    for end, pins in (("a", bb["pa"]), ("b", bb["pb"])):
        pc = np.array([pcen(p) for p in pins])
        ref = pins[0].GetParentFootprint().GetReference()
        ax = 1 if np.ptp(pc[:, 0]) > np.ptp(pc[:, 1]) else 0     # exit axis perpendicular to the row
        if len(pins) == 1: ax = 0
        rowc = round(float(np.mean(pc[:, ax])), 0)
        gk = (ref, ax, rowc)
        # a row of the same part on the same line (within 3 mm) is one group
        for k in groups:
            if k[0] == ref and k[1] == ax and abs(k[2] - rowc) < 3.0: gk = k; break
        g = groups.setdefault(gk, dict(pins=[], ax=ax, ref=ref, bundles=[]))
        for p in pins:
            if p not in g["pins"]: g["pins"].append(p)
        g["bundles"].append((bi_, end))
        bb["g" + end] = gk
GK = list(groups)
for gk in GK:
    g = groups[gk]
    g["pcs"] = [pcen(p) for p in g["pins"]]
    g["nets"] = {p.GetNetCode() for p in g["pins"]}
    g["nl"] = max(B[bi_]["n"] for bi_, _ in g["bundles"])
    g["F"] = {lay: group_F(g["pins"], g["pcs"], g["ax"], 1, lay, g["nl"]) for lay in (BL, FL)}
    g["Fmax"] = max(g["F"].values())
    g["A0pos"] = {s: max(s * pc[g["ax"]] for pc in g["pcs"]) * s for s in (1, -1)}
    g["rect"] = {}
    for s in (1, -1):
        lat = 1 - g["ax"]
        lv = [pc[lat] for pc in g["pcs"]]
        half = max(max(mm(p.GetSize().x), mm(p.GetSize().y)) / 2 for p in g["pins"])
        g["rect"][s] = grid_rect(g["ax"], g["A0pos"][s] + s * (half + 0.05), g["A0pos"][s] + s * g["Fmax"], min(lv) - 0.5, max(lv) + 0.5)

# ---------- choose the side per group: all 2^g combinations, fewest hits (pads, edge, other groups' fans)
allpad = {}
def padhits(g, s):
    m = g["rect"][s]
    pm = pad_mask(FL, g["nets"]) | pad_mask(BL, g["nets"]) | edge
    return int((m & pm).sum())
ph = {(gk, s): padhits(groups[gk], s) for gk in GK for s in (1, -1)}
ov = {}
for i, gi in enumerate(GK):
    for gj in GK[i + 1:]:
        for si in (1, -1):
            for sj in (1, -1):
                ov[(gi, si, gj, sj)] = int((groups[gi]["rect"][si] & groups[gj]["rect"][sj]).sum())
import itertools
best_c = None
for combo in itertools.product((1, -1), repeat=len(GK)):
    sc = sum(ph[(gk, s)] for gk, s in zip(GK, combo))
    ovl = 0
    for i, gi in enumerate(GK):
        for j in range(i + 1, len(GK)):
            ovl += ov[(gi, combo[i], GK[j], combo[j])]
    # tie-break: prefer the side facing the other end
    face = 0
    for gk, s in zip(GK, combo):
        g = groups[gk]
        for bi_, end in g["bundles"]:
            oth = B[bi_]["pb" if end == "a" else "pa"]
            oc = np.mean([pcen(p) for p in oth], 0); mc = np.mean(g["pcs"], 0)
            face += (1 if (oc[g["ax"]] - mc[g["ax"]]) * s >= 0 else 0)
    key = (sc + ovl, -face)
    if best_c is None or key < best_c[0]: best_c = (key, combo, sc, ovl)
SIDE = dict(zip(GK, best_c[1]))
side_report = {str(gk): dict(side=("+-"[0 if SIDE[gk] > 0 else 1]) + "xy"[groups[gk]["ax"]], pad_cells=ph[(gk, SIDE[gk])], other_side_pad_cells=ph[(gk, -SIDE[gk])], th=th_group(groups[gk]["pins"])) for gk in GK}
resv = {gk: groups[gk]["rect"][SIDE[gk]] for gk in GK}

# ---------- per-bundle ribbon search; direct bundles first (they may shrink a group's depth)
gF = {(gk, lay): groups[gk]["F"][lay] for gk in GK for lay in (BL, FL)}
Bp = {}
for bi_, bb in enumerate(B):
    bb["nets"] = [p.GetNetCode() for p in bb["pa"]]
    bb["names"] = [board.GetNetInfo().GetNetItem(x).GetNetname() for x in bb["nets"]]
    for x, nm in zip(bb["nets"], bb["names"]): netcode[nm] = x
    bb["pca"] = [pcen(p) for p in bb["pa"]]; bb["pcb"] = [pcen(p) for p in bb["pb"]]
    ca = np.mean(bb["pca"], 0); cb = np.mean(bb["pcb"], 0)
    bb["D"] = float(np.linalg.norm(cb - ca))
    bb["sa"] = SIDE[bb["ga"]]; bb["sb"] = SIDE[bb["gb"]]
    bb["axa"] = groups[bb["ga"]]["ax"]; bb["axb"] = groups[bb["gb"]]["ax"]
    bb["direct"] = bb["D"] < groups[bb["ga"]]["Fmax"] + groups[bb["gb"]]["Fmax"] + 3.0


def endpt(bb, end, lay):
    gk = bb["g" + end]; g = groups[gk]; ax = g["ax"]; s = SIDE[gk]
    pcs = bb["pc" + end]
    ctr = sum(pc[1 - ax] for pc in pcs) / len(pcs)
    A = g["A0pos"][s] * 1.0
    a_ax = A + s * gF[(gk, lay)]
    mk = (lambda a_, l_: (a_, l_)) if ax == 0 else (lambda a_, l_: (l_, a_))
    return mk(a_ax, ctr), mk(s, 0), ax, s


order_b = sorted(range(len(B)), key=lambda i: (not B[i]["direct"], i))
for bi_ in order_b:
    bb = B[bi_]; n = bb["n"]; nets = bb["nets"]; nnames = bb["names"]
    Wr = (n - 1) * pe + w + 2 * CLR
    info = dict(bundle=bb["key"], n=n, ga=str(bb["ga"]), gb=str(bb["gb"]), laid=False, direct=bb["direct"])
    best = None; why = collections.Counter()
    for lay in (BL, FL):
        if bb["direct"]:
            # shrink the groups' depths so that the two fan ends fit between the parts
            Fa, Fb = gF[(bb["ga"], lay)], gF[(bb["gb"], lay)]
            f_ = min(1.0, max(bb["D"] - 0.5, 0.5) / (Fa + Fb))
            gF[(bb["ga"], lay)] = Fa * f_; gF[(bb["gb"], lay)] = Fb * f_
        Ca, da, axa, sga = endpt(bb, "a", lay); Cb, db, axb, sgb = endpt(bb, "b", lay)
        if bb["direct"]:
            P = [Ca, Cb]; ln = math.dist(Ca, Cb)
            if best is None or ln < best[0] - 1e-9: best = (ln, lay, P, Ca, Cb)
            continue
        other = np.zeros((H, W), bool)
        for gk in GK:
            if gk not in (bb["ga"], bb["gb"]): other |= resv[gk]
        obst = pad_mask(lay, set(nets)) | edge | laid[lay] | other
        free = [~binary_dilation(obst, structure=L.line_elem(d, Wr)) for d in range(8)]
        lab = label(np.any(free, axis=0), structure=np.ones((3, 3), int))[0]
        done = False
        for ta in STUBS:
            for tb in STUBS:
                s_ = (Ca[0] + da[0] * ta, Ca[1] + da[1] * ta); e_ = (Cb[0] + db[0] * tb, Cb[1] + db[1] * tb)
                cand = L.search(obst, Wr, ridx(*s_), ridx(*e_), 0.5, free, lab)
                why[L.SEARCH_WHY[0] if not cand else "found"] += 1
                if cand:
                    RAW = [(X0 + c[1] * G, Y0 + c[0] * G) for c in cand]
                    P = [Ca] + L.simplify(RAW, 0.3) + [Cb]
                    ln = sum(math.dist(p, q) for p, q in zip(P, P[1:]))
                    if best is None or ln < best[0] - 1e-9: best = (ln, lay, P, Ca, Cb)
                    done = True; break
            if done: break
    info["searches"] = dict(why)
    if best is None: report.append(info); continue
    ln, lay, P, Ca, Cb = best
    nx, ny = -(P[1][1] - P[0][1]), P[1][0] - P[0][0]
    order = sorted(range(n), key=lambda i: (bb["pca"][i][0] - P[0][0]) * nx + (bb["pca"][i][1] - P[0][1]) * ny)
    polys = {i: L.offset_pts(P, (k - (n - 1) / 2) * pe) for k, i in enumerate(order)}
    bb["polys"] = polys; bb["lay"] = lay
    mine = []
    for i in range(n):
        for p, q in zip(polys[i], polys[i][1:]):
            if math.dist(p, q) > 1e-6: mine.append(dict(net=nnames[i], pin=None, layer=lay, a=p, b=q, w=w))
    pieces += mine
    for q in mine:
        for (x, y) in L._dense([q["a"], q["b"]]):
            i_, j_ = ridx(x, y)
            if 0 <= i_ < H and 0 <= j_ < W: laid[q["layer"]][i_, j_] = True
    for lyr in (FL, BL): laid[lyr] = binary_dilation(laid[lyr], iterations=int(math.ceil((w / 2) / G)) + 1)
    info.update(laid=True, layer=LN[lay], ribbon_mm=round(ln, 1), vias=0)
    info["pins"] = [dict(net=nnames[i], a=(bb["pa"][i].GetParentFootprint().GetReference(), bb["pa"][i].GetNumber()), b=(bb["pb"][i].GetParentFootprint().GetReference(), bb["pb"][i].GetNumber())) for i in range(n)]
    bb["info"] = info
    report.append(info)

# ---------- joint fans: each group once, for all its laid bundles
for gk in GK:
    g = groups[gk]; ax = g["ax"]; s = SIDE[gk]
    ents = []     # (pin, net, pc, lanept, lay)
    for bi_, end in g["bundles"]:
        bb = B[bi_]
        if "polys" not in bb: continue
        for i in range(bb["n"]):
            lp = bb["polys"][i][0] if end == "a" else bb["polys"][i][-1]
            ents.append((bb["p" + end][i], bb["names"][i], bb["pc" + end][i], lp, bb["lay"]))
    if not ents: continue
    # one entry per pin
    seen_ = {}
    for e in ents: seen_.setdefault(id(e[0]), e)
    ents = list(seen_.values())
    F = max(gF[(gk, e[4])] for e in ents)
    fp, vp = fan_geom2([e[0] for e in ents], [e[1] for e in ents], [e[2] for e in ents], [e[3] for e in ents], [e[4] for e in ents], ax, s, F)
    pieces += fp; vias += vp
for r in report:
    r["vias"] = len(vias)

