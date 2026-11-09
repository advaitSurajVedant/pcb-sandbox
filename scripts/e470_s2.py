"""E470 s2 (assembled by scripts/_e470_s2_build.py from e470_s1 head/tail + _e470_s2_mid): karabas bus ribbons laid WHOLE from per-pin fans at both ends (dry fit, no router change, no job).
Run: /usr/bin/python3 scripts/e470_s2.py  -> runs/builder/e470/s1.json, s1_table.md, lay.kicad_pcb
Input forbidden: E465 lay segments, e465/cut.json, e469/s1_cut.json (not read). Ribbon search = lane_ribbon_lay.search.
Per bundle: exit axis perpendicular to the pin row, sign toward the bundle's other end (designer side is NOT read for the layout).
Ribbon centreline = [fan-end centroid A] + search path + [fan-end centroid B]; lanes offset from it; lane ends ARE the fan ends."""
import sys, math, json, re, os, collections
sys.path.insert(0, ".")
import numpy as np
import pcbnew
from scipy.ndimage import binary_dilation, label
from router.fr_keepout import lane_ribbon_lay as L

R = "runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/"
INP = R + "input.kicad_pcb"
DES = "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
OUT = "runs/builder/e470/"
os.makedirs(OUT, exist_ok=True)
ap = L.ap; G = L.G; mm = pcbnew.ToMM
SETS = [("J5", "RN5"), ("J6", "U2"), ("RN5", "U6"), ("J5", "U6"), ("U1", "U2")]
CLR = 0.2; TOL = 0.002; VD = 0.8; VP = 1.0; TW = 0.15
FL, BL = pcbnew.F_Cu, pcbnew.B_Cu
LN = {FL: "F.Cu", BL: "B.Cu"}
board = pcbnew.LoadBoard(INP)
rb = ap.bundles_only(INP)
bund = [b for b in rb["list"] if (b["a"], b["b"]) in SETS]
bund.sort(key=lambda b: SETS.index((b["a"], b["b"])))
pads = list(board.GetPads())
pbox = {}
for p in pads:
    bb = p.GetBoundingBox(); pbox[id(p)] = (mm(bb.GetX()), mm(bb.GetY()), mm(bb.GetRight()), mm(bb.GetBottom()))
xs, ys = [], []
for g in board.GetDrawings():
    if g.GetLayer() == pcbnew.Edge_Cuts:
        bb = g.GetBoundingBox(); xs += [mm(bb.GetLeft()), mm(bb.GetRight())]; ys += [mm(bb.GetTop()), mm(bb.GetBottom())]
X0, Y0 = min(xs), min(ys)
W, H = int((max(xs) - X0) / G) + 1, int((max(ys) - Y0) / G) + 1
ridx = lambda x, y: (int(round((y - Y0) / G)), int(round((x - X0) / G)))
ns = board.GetDesignSettings().m_NetSettings.GetDefaultNetclass()
w = mm(ns.GetTrackWidth()); pe = w + CLR + 0.05
edge = np.zeros((H, W), bool); edge[:6, :] = edge[-6:, :] = True; edge[:, :6] = edge[:, -6:] = True


def pad_at(x, y):
    best = None
    for p in pads:
        q = p.GetPosition(); d = math.hypot(mm(q.x) - x, mm(q.y) - y)
        if d < 0.3 and p.GetNetCode() != 0 and (best is None or d < best[0]): best = (d, p)
    return best[1]


def pad_mask(layer, skip):
    m = np.zeros((H, W), bool)
    for p in pads:
        if not p.IsOnLayer(layer) or p.GetNetCode() in skip: continue
        x0, y0, x1, y1 = pbox[id(p)]
        i0 = int(math.floor((y0 - Y0) / G)); j0 = int(math.floor((x0 - X0) / G)); i1 = int(math.ceil((y1 - Y0) / G)); j1 = int(math.ceil((x1 - X0) / G))
        m[max(i0, 0):max(i1 + 1, 0), max(j0, 0):max(j1 + 1, 0)] = True
    return m


def pad_hit(net, lay, a, b, wd):
    m = wd / 2 + CLR - TOL
    lo = (min(a[0], b[0]) - m, min(a[1], b[1]) - m); hi = (max(a[0], b[0]) + m, max(a[1], b[1]) + m)
    k = max(2, int(math.dist(a, b) / 0.05))
    for p in pads:
        if p.GetNetCode() == net or not p.IsOnLayer(lay): continue
        x0, y0, x1, y1 = pbox[id(p)]
        if x1 < lo[0] or x0 > hi[0] or y1 < lo[1] or y0 > hi[1]: continue
        for i in range(k + 1):
            t = i / k; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            if x0 - m <= x <= x1 + m and y0 - m <= y <= y1 + m: return True
    return False


def via_pad_hit(net, p_):
    m = VD / 2 + CLR - TOL
    for p in pads:
        if p.GetNetCode() == net: continue
        x0, y0, x1, y1 = pbox[id(p)]
        if x0 - m <= p_[0] <= x1 + m and y0 - m <= p_[1] <= y1 + m: return True
    return False


def dseg(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    t = 0 if dx == dy == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def sdist(a, c, e, f):
    def cr(o, p, q): return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    if cr(a, c, e) * cr(a, c, f) < 0 and cr(e, f, a) * cr(e, f, c) < 0: return 0.0
    return min(dseg(a, e, f), dseg(c, e, f), dseg(e, a, c), dseg(f, a, c))


def pin_layer(p):
    f, b = p.IsOnLayer(FL), p.IsOnLayer(BL)
    return None if (f and b) else (FL if f else BL)   # None = through-hole


def exit_axis(pts, other, comp_c):
    """returns (ax, sg): axis 0=x 1=y, sg=+-1 direction away from the pins toward the other end"""
    pts = np.array(pts); u = other - pts.mean(0)
    ax = None
    if len(pts) >= 2:
        sx, sy = np.ptp(pts[:, 0]), np.ptp(pts[:, 1])
        if sx > 1.5 * sy: ax = 1
        elif sy > 1.5 * sx: ax = 0
    if ax is None: ax = 0 if abs(u[0]) >= abs(u[1]) else 1
    sg = 1 if u[ax] >= 0 else -1
    return ax, sg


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

# ---- count
bad_piece = collections.defaultdict(set)     # index -> reasons
for i, q in enumerate(pieces):
    if pad_hit(netcode[q["net"]], q["layer"], q["a"], q["b"], q["w"]): bad_piece[i].add("pad")
clash_pairs = set()
for i, q in enumerate(pieces):
    for j in range(i + 1, len(pieces)):
        r = pieces[j]
        if r["net"] == q["net"] or r["layer"] != q["layer"]: continue
        if sdist(q["a"], q["b"], r["a"], r["b"]) - q["w"] / 2 - r["w"] / 2 < CLR - TOL:
            clash_pairs.add((i, j)); bad_piece[i].add("own"); bad_piece[j].add("own")
vbad = collections.defaultdict(set)
for k, v in enumerate(vias):
    if via_pad_hit(netcode[v["net"]], v["pos"]): vbad[k].add("viapad")
    for i, q in enumerate(pieces):
        if q["net"] != v["net"] and dseg(v["pos"], q["a"], q["b"]) - q["w"] / 2 - VD / 2 < CLR - TOL:
            vbad[k].add("viaseg"); bad_piece[i].add("own"); clash_pairs.add((i, -k - 1))
    for k2, v2 in enumerate(vias):
        if k2 > k and v2["net"] != v["net"] and math.dist(v["pos"], v2["pos"]) - VD < CLR - TOL:
            vbad[k].add("viavia"); vbad[k2].add("viavia"); clash_pairs.add((-k - 1, -k2 - 1))
pad_mm = sum(math.dist(q["a"], q["b"]) for i, q in enumerate(pieces) if "pad" in bad_piece[i])
pad_mm_lane = sum(math.dist(q["a"], q["b"]) for i, q in enumerate(pieces) if "pad" in bad_piece[i] and q["pin"] is None)
pad_mm_fan = pad_mm - pad_mm_lane
# per pin / per net
netpieces = collections.defaultdict(list)
for i, q in enumerate(pieces): netpieces[q["net"]].append(i)
rows, tot, fit, fitfan, th_tot = [], collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
joined_hist = collections.Counter()
for r in report:
    if not r["laid"]:
        for nm in []: pass
    for pn in r.get("pins", []):
        nm = pn["net"]
        pcs_ = [pieces[i] for i in netpieces[nm]]
        lane_ids = [i for i in netpieces[nm] if pieces[i]["pin"] is None]
        endj = 0
        for end in ("a", "b"):
            pk = pn[end]
            if any(q["pin"] is not None and (q["pin"].GetParentFootprint().GetReference(), q["pin"].GetNumber()) == tuple(pk) for q in pcs_) and lane_ids: endj += 1
        joined_hist[endj] += 1
        lane_bad = any(bad_piece[i] for i in lane_ids)
        nclash = sum(1 for (i, j) in clash_pairs if (i >= 0 and pieces[i]["net"] == nm) or (j >= 0 and pieces[j]["net"] == nm))
        nold = 0
        padmm = sum(math.dist(pieces[i]["a"], pieces[i]["b"]) for i in netpieces[nm] if "pad" in bad_piece[i])
        lanemm = sum(math.dist(pieces[i]["a"], pieces[i]["b"]) for i in lane_ids)
        pn.update(joined=endj, old_segments=nold, clashes=nclash, pad_hit_mm=round(padmm, 2), lane_mm=round(lanemm, 1))
        for end in ("a", "b"):
            pk = tuple(pn[end])
            pinpcs = [i for i in netpieces[nm] if pieces[i]["pin"] is not None and (pieces[i]["pin"].GetParentFootprint().GetReference(), pieces[i]["pin"].GetNumber()) == pk]
            pinvias = [k for k, v in enumerate(vias) if v["net"] == nm and (v["pin"].GetParentFootprint().GetReference(), v["pin"].GetNumber()) == pk]
            fanbad = any(bad_piece[i] for i in pinpcs) or any(vbad[k] for k in pinvias)
            pobj = next(p for p in pads if p.GetParentFootprint().GetReference() == pk[0] and p.GetNumber() == pk[1] and p.GetNetname() == nm)
            kind = "TH" if pin_layer(pobj) is None else "SMD"
            key = pk
            if key in tot and False: pass
            pn.setdefault("fit_" + end, dict(kind=kind, fan_ok=not fanbad, whole_ok=(not fanbad) and not lane_bad))
        rows.append(pn)
seen = set(); pinfit = {}
for pn in rows:
    for end in ("a", "b"):
        pk = tuple(pn[end])
        if pk in seen: continue
        seen.add(pk); f = pn["fit_" + end]
        tot[f["kind"]] += 1; fit[f["kind"]] += f["whole_ok"]; fitfan[f["kind"]] += f["fan_ok"]
# written board + ribbon mm
txt = open(INP).read()
nets_ = {n_: int(i) for i, n_ in re.findall(r'\(net (\d+) "([^"]*)"\)', txt)}
add = ['(segment (start %.4f %.4f) (end %.4f %.4f) (width %.3f) (layer "%s") (net %d))' % (q["a"][0], q["a"][1], q["b"][0], q["b"][1], q["w"], LN[q["layer"]], nets_[q["net"]]) for q in pieces]
add += ['(via (at %.4f %.4f) (size %.2f) (drill 0.4) (layers "F.Cu" "B.Cu") (net %d))' % (v["pos"][0], v["pos"][1], VD, nets_[v["net"]]) for v in vias]
open(OUT + "lay2.kicad_pcb", "w").write(txt.rstrip().rstrip(")") + "\n" + "\n".join(add) + "\n)\n")
res = ap.bundles_only(INP, OUT + "lay2.kicad_pcb", DES)
sbs = {}
for x in res["list"]:
    k = (x["a"], x["b"])
    if k in SETS and k not in sbs: sbs[k] = (x["ours_mm"], x["designer_mm"])
ribbon_mm = sum(v[0] for v in sbs.values()); des_mm = sum(v[1] for v in sbs.values())
for r in report:
    r.pop("pins", None) if False else None
summary = dict(sides=side_report, nets=len(rows), joined_hist=dict(joined_hist), old_segments=0, own_clash_pairs=len(clash_pairs),
               pad_hit_mm=round(pad_mm, 1), pad_hit_lane_mm=round(pad_mm_lane, 1), pad_hit_fan_mm=round(pad_mm_fan, 1),
               total=dict(tot), fit_whole=dict(fit), fit_fan_only=dict(fitfan), ribbon_mm=round(ribbon_mm, 1), designer_mm=round(des_mm, 1),
               side_by_side={"%s-%s" % k: v for k, v in sbs.items()}, vias=len(vias), unlaid=[r["bundle"] for r in report if not r["laid"]])
json.dump(dict(summary=summary, bundles=[{k: v for k, v in r.items() if k != "pins"} for r in report],
               nets=[{k: (list(v) if isinstance(v, tuple) else v) for k, v in pn.items()} for pn in rows]), open(OUT + "s2.json", "w"), indent=1, default=str)
with open(OUT + "s2_table.md", "w") as f:
    f.write("| net | a | b | joined | old segs | clashes | pad-hit mm | lane mm | fit a | fit b |\n|" + "---|" * 10 + "\n")
    for pn in rows:
        f.write("| %s | %s.%s | %s.%s | %d | 0 | %d | %.2f | %.1f | %s/%s | %s/%s |\n" % (pn["net"], *pn["a"], *pn["b"], pn["joined"], pn["clashes"], pn["pad_hit_mm"], pn["lane_mm"],
                pn["fit_a"]["kind"], "Y" if pn["fit_a"]["whole_ok"] else "n", pn["fit_b"]["kind"], "Y" if pn["fit_b"]["whole_ok"] else "n"))
print(json.dumps(summary)[:1500])

def _hitpads(q):
    m = q["w"] / 2 + CLR - TOL; res = set()
    for p in pads:
        if p.GetNetCode() == netcode[q["net"]] or not p.IsOnLayer(q["layer"]): continue
        x0, y0, x1, y1 = pbox[id(p)]
        k = max(2, int(math.dist(q["a"], q["b"]) / 0.05))
        for i in range(k + 1):
            t = i / k; x = q["a"][0] + (q["b"][0] - q["a"][0]) * t; y = q["a"][1] + (q["b"][1] - q["a"][1]) * t
            if x0 - m <= x <= x1 + m and y0 - m <= y <= y1 + m: res.add(p.GetParentFootprint().GetReference() + "." + p.GetNumber()); break
    return sorted(res)
json.dump([dict(net=q["net"], pin=(q["pin"] is not None), layer=LN[q["layer"]], a=[round(v, 2) for v in q["a"]], b=[round(v, 2) for v in q["b"]], pads=_hitpads(q)) for i, q in enumerate(pieces) if "pad" in bad_piece[i]], open(OUT + "s2_padhits.json", "w"), indent=0)
