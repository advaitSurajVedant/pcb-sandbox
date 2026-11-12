"""E516 step 2: own lay of P8000's blocking bundles from the BARE board (no designer copper read here).
Each bundle: fan from its pin row -> one fat wire (A* on a grid, both layers, vias only as a staggered row with
taper) -> n parallel tracks at pitch. Longest bundle first; each laid bundle is an obstacle for the next.
usage: python3 scripts/e516_lay.py [bundle idx,...]   writes runs/builder/e519/s2/lay.json"""
import heapq, importlib.util, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = A
spec.loader.exec_module(A)

OUT = ROOT / "runs/builder/e519/s2"
OUT.mkdir(parents=True, exist_ok=True)
INP = ROOT / "runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/input.kicad_pcb"
CLR, W, VIA, EDGE_CLR = 0.15, 0.2032, 0.6, 0.3
PITCH = W + CLR + 0.0          # 0.3532
VPITCH = VIA + CLR + 0.05      # via row pitch 0.8
G = 0.3
SLACK = G * 0.71
TAPER = 1.0
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
DL = [1, 2 ** .5] * 4
BLOCKING = [17, 0, 7, 9]

B = A.parse_board(INP)
bun = json.load(open(OUT.parent / "bundles.json"))["list"]
X0, Y0 = B["bbox"][0] - 3, B["bbox"][1] - 3
NX = int((B["bbox"][2] + 3 - X0) / G) + 2
NY = int((B["bbox"][3] + 3 - Y0) / G) + 2
import numpy as np


def padbox(p):
    w, h, ang = p[2], p[3], p[4] % 180
    if abs(ang - 90) < 1:
        w, h = h, w
    elif min(ang, 180 - ang) > 1:
        w = h = max(w, h)
    return w / 2, h / 2


def stamp(mask, x0, y0, x1, y1):
    i0, i1 = max(0, int((min(x0, x1) - X0) / G)), min(NX, int((max(x0, x1) - X0) / G) + 2)
    j0, j1 = max(0, int((min(y0, y1) - Y0) / G)), min(NY, int((max(y0, y1) - Y0) / G) + 2)
    if i1 > i0 and j1 > j0:
        mask[j0:j1, i0:i1] = True


def stamp_seg(mask, a, b, r):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    k = max(1, int(L / (G / 2)))
    for i in range(k + 1):
        x, y = a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k
        stamp(mask, x - r, y - r, x + r, y + r)


def pad_gap_pt(p, x, y):
    """distance from point to pad copper (0 inside)."""
    dx, dy = A.rot(x - p[0], y - p[1], -p[4])
    if p[5] == 1:
        return max(0.0, math.hypot(dx, dy) - max(p[2], p[3]) / 2)
    if p[5] in (2, 3):  # oval: stadium; roundrect: corner radius 25% of the short side
        r = min(p[2], p[3]) / 2 if p[5] == 2 else 0.25 * min(p[2], p[3])
        ex, ey = abs(dx) - (p[2] / 2 - r), abs(dy) - (p[3] / 2 - r)
        return max(0.0, math.hypot(max(ex, 0), max(ey, 0)) - r) if (ex > 0 or ey > 0) else 0.0
    ex, ey = abs(dx) - p[2] / 2, abs(dy) - p[3] / 2
    return math.hypot(max(ex, 0), max(ey, 0)) if (ex > 0 or ey > 0) else 0.0


def seg_hits_pads(a, b, layer, net, pads, w):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    k = max(1, int(L / 0.1))
    for p in pads:
        if p[7] == net or not (p[6] >> layer) & 1:
            continue
        if min(abs(a[0] - p[0]), abs(b[0] - p[0])) > L + 3 and False:
            continue
        for i in range(k + 1):
            x, y = a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k
            if abs(x - p[0]) > 4 or abs(y - p[1]) > 4:
                continue
            if pad_gap_pt(p, x, y) < CLR + w / 2 - 0.005:
                return True
    return False


def build_masks(fw, vw, laid, skip_pads=()):
    """blocked masks for track-mode (fat wire width fw) and via-mode (row width vw), per layer."""
    mt = [np.zeros((NY, NX), bool) for _ in range(2)]
    mv = [np.zeros((NY, NX), bool) for _ in range(2)]
    for i, p in enumerate(B["pads"]):
        hx, hy = padbox(p)
        for li in range(2):
            if (p[6] >> li) & 1:
                for m, ww in ((mt, fw), (mv, vw)):
                    r = ww / 2 + CLR + SLACK
                    stamp(m[li], p[0] - hx - r, p[1] - hy - r, p[0] + hx + r, p[1] + hy + r)
    for e in B["edges"]:
        for i in range(0, len(e) - 2, 2):
            for li in range(2):
                stamp_seg(mt[li], (e[i], e[i + 1]), (e[i + 2], e[i + 3]), fw / 2 + EDGE_CLR + SLACK)
                stamp_seg(mv[li], (e[i], e[i + 1]), (e[i + 2], e[i + 3]), vw / 2 + EDGE_CLR + SLACK)
    for t in laid["tracks"]:
        for m, ww in ((mt, fw), (mv, vw)):
            stamp_seg(m[t["layer"]], (t["x1"], t["y1"]), (t["x2"], t["y2"]), ww / 2 + CLR + t["w"] / 2 + SLACK)
    for v in laid["vias"]:
        for li in range(2):
            for m, ww in ((mt, fw), (mv, vw)):
                r = ww / 2 + CLR + v["size"] / 2 + SLACK
                stamp(m[li], v["x"] - r, v["y"] - r, v["x"] + r, v["y"] + r)
    return mt, mv


def cell(x, y):
    return int(round((x - X0) / G)), int(round((y - Y0) / G))


def xy(i, j):
    return X0 + i * G, Y0 + j * G


def astar(mt, mv, s, sd, layers0, g, gd):
    (si, sj), (gi, gj) = s, g
    mvb = mv[0] | mv[1]
    open_ = []
    best = {}
    par = {}

    def h(i, j):
        dx, dy = abs(i - gi), abs(j - gj)
        return max(dx, dy) + 0.414 * min(dx, dy)

    for L in layers0:
        if mt[L][sj, si]:
            continue
        st = (L, si, sj, sd)
        best[st] = 0.0
        heapq.heappush(open_, (h(si, sj), 0.0, st))
    n = 0
    while open_:
        f, gc, st = heapq.heappop(open_)
        if best.get(st, 1e18) < gc - 1e-9:
            continue
        L, i, j, d = st
        n += 1
        if n > 4_000_000:
            return None
        if (i, j) == (gi, gj) and d == gd:
            path = [st]
            while path[-1] in par:
                path.append(par[path[-1]])
            return path[::-1]
        # layer change (row of vias)
        if not mvb[j, i] and not mt[1 - L][j, i]:
            ns = (1 - L, i, j, d)
            c = gc + 20
            if c < best.get(ns, 1e18):
                best[ns] = c
                par[ns] = st
                heapq.heappush(open_, (c + h(i, j), c, ns))
        for t in (0, 1, -1):
            nd = (d + t) % 8
            ni, nj = i + DIRS[nd][0], j + DIRS[nd][1]
            if not (0 <= ni < NX and 0 <= nj < NY) or mt[L][nj, ni]:
                continue
            if nd % 2 == 1 and (mt[L][j, ni] and mt[L][nj, i]):
                continue
            c = gc + DL[nd] + (4.0 if t else 0.0)
            ns = (L, ni, nj, nd)
            if c < best.get(ns, 1e18):
                best[ns] = c
                par[ns] = st
                heapq.heappush(open_, (c + h(ni, nj), c, ns))
    return None


def end_geom(ends, other_c):
    """row axis, the two outward normals, pins ordered along lat for each normal."""
    pts = np.array(ends)
    c = pts.mean(0)
    sx, sy = np.ptp(pts[:, 0]), np.ptp(pts[:, 1])
    ax = (1, 0) if sx > sy else (0, 1)
    nrm = [(-ax[1], ax[0]), (ax[1], -ax[0])]
    # side facing the other end first
    nrm.sort(key=lambda n: -((other_c[0] - c[0]) * n[0] + (other_c[1] - c[1]) * n[1]))
    return c, ax, nrm


def fan_for(ends, nets, pad_net, pads, other_c, mask_layers, obst_laid, mt=None, toward=False):
    n = len(ends)
    c, ax, nrms = end_geom(ends, other_c)
    pts = np.array(ends)
    disp = max(np.ptp(pts[:, 0]), np.ptp(pts[:, 1])) / 2
    found = {}
    for F, S in [(f, s_) for f in (3, 4, 5, 6, 7, 8, 9, 10, 12, 15) for s_ in (0, 1.6)]:
        if S and F < S + 1:
            continue
        for nrm in nrms:
            cx, cy = c[0] + nrm[0] * F, c[1] + nrm[1] * F
            ci, cj = cell(cx, cy)
            cx, cy = xy(ci, cj)
            lat = (-nrm[1], nrm[0])           # left normal of travel direction nrm (y down: consistent with offsets)
            # rank by projection on lat
            proj = [(p[0] - cx) * lat[0] + (p[1] - cy) * lat[1] for p in ends]
            order = sorted(range(n), key=lambda i: proj[i])
            rank = {w: r for r, w in enumerate(order)}
            for layer in mask_layers:
                ok = True
                if mt is not None:
                    # the fat wire needs a free straight run of 5 cells leaving the fan end (away from the row)
                    sg = 1
                    for q in range(0, 6):
                        qi, qj = ci + sg * nrm[0] * q, cj + sg * nrm[1] * q
                        if not (0 <= qi < NX and 0 <= qj < NY) or mt[layer][qj, qi]:
                            ok = False
                            break
                if not ok:
                    continue
                fan = []
                for w in range(n):
                    o = (rank[w] - (n - 1) / 2) * PITCH
                    sp = (cx + lat[0] * o, cy + lat[1] * o)
                    pin = (ends[w][0], ends[w][1])
                    pts = [pin] + ([(pin[0] + nrm[0] * S, pin[1] + nrm[1] * S)] if S else []) + [sp]
                    fan.append(pts)
                    if any(seg_hits_pads(pts[q], pts[q + 1], layer, pad_net[w], pads, W) for q in range(len(pts) - 1)):
                        ok = False
                        break
                if ok and (nrm, layer) not in found:
                    found[(nrm, layer)] = dict(c=(cx, cy), cell=(ci, cj), nrm=nrm, lat=lat, rank=rank, layer=layer, fan=fan, F=F, S=S)
    return list(found.values())


def simplify(cells):
    """cells: list of (L,i,j,d). -> vertices [(x,y,L)] with via repeats."""
    pts = []
    for k, (L, i, j, d) in enumerate(cells):
        x, y = xy(i, j)
        if pts and (pts[-1][0], pts[-1][1]) == (x, y) and pts[-1][2] != L:
            pts.append((x, y, L, True))
            continue
        pts.append((x, y, L, False))
    out = [pts[0]]
    for k in range(1, len(pts) - 1):
        a, b, c = out[-1], pts[k], pts[k + 1]
        if b[3] or a[3] and False:
            out.append(b)
            continue
        if b[2] == a[2] == c[2] and (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) == 0 \
                and abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) < 1e-9 \
                and (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]) > 0:
            continue
        out.append(b)
    out.append(pts[-1])
    return out


def wires_from_path(verts, n, rank_of, nets, fa, fb):
    """verts: [(x,y,L,isvia_second)] ; returns tracks, vias for n wires."""
    # split into per-layer polylines with via points (vertex pairs with same xy)
    R = VPITCH / PITCH
    # build vertex list with scale; insert taper vertices around vias
    V = []  # (x,y,L,scale,isvia)
    for k, (x, y, L, sec) in enumerate(verts):
        V.append([x, y, L, 1.0, False])
    # mark via vertex pairs
    vias_at = []
    k = 0
    full = []
    for k, v in enumerate(V):
        full.append(v)
    # insert taper points: for via pair (k-1,k)
    res = []
    for k, v in enumerate(V):
        res.append(v)
    out = []
    for k, v in enumerate(V):
        isv = (k > 0 and (V[k - 1][0], V[k - 1][1]) == (v[0], v[1]) and V[k - 1][2] != v[2]) or \
              (k + 1 < len(V) and (V[k + 1][0], V[k + 1][1]) == (v[0], v[1]) and V[k + 1][2] != v[2])
        v[4] = isv
        v[3] = R if isv else 1.0
    # taper vertices: before the first of a via pair, after the second
    seq = []
    for k, v in enumerate(V):
        if v[4] and not (k > 0 and V[k - 1][4] and (V[k - 1][0], V[k - 1][1]) == (v[0], v[1])):
            # first of pair: add taper point behind on previous segment
            if seq:
                p = seq[-1]
                L = math.hypot(v[0] - p[0], v[1] - p[1])
                t = min(TAPER, L * 0.5)
                if L > 1e-6 and t > 0.05:
                    seq.append([v[0] - (v[0] - p[0]) / L * t, v[1] - (v[1] - p[1]) / L * t, p[2], 1.0, False])
            seq.append(v)
        elif v[4]:
            seq.append(v)
            # taper after
            if k + 1 < len(V):
                q = V[k + 1]
                L = math.hypot(q[0] - v[0], q[1] - v[1])
                t = min(TAPER, L * 0.5)
                if L > 1e-6 and t > 0.05:
                    seq.append([v[0] + (q[0] - v[0]) / L * t, v[1] + (q[1] - v[1]) / L * t, v[2], 1.0, False])
        else:
            seq.append(v)
    # drop duplicate points (non-via)
    # unique direction normals per vertex using distinct neighbors on same layer
    def nrm_of(a, b):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        return (-(b[1] - a[1]) / L, (b[0] - a[0]) / L) if L > 1e-9 else None

    # normals: for vertex k, prev segment (distinct point before) and next segment
    m = len(seq)
    pn = [None] * m
    nn = [None] * m
    for k in range(m):
        j = k - 1
        while j >= 0 and nrm_of(seq[j], seq[k]) is None:
            j -= 1
        pn[k] = nrm_of(seq[j], seq[k]) if j >= 0 else None
        j = k + 1
        while j < m and nrm_of(seq[k], seq[j]) is None:
            j += 1
        nn[k] = nrm_of(seq[k], seq[j]) if j < m else None
    # sign convention: lat = (-nrm_y, nrm_x) of travel direction (same as nrm_of)
    tracks, vias = [], []
    for w in range(n):
        o0 = (rank_of[w] - (n - 1) / 2) * PITCH
        P = []
        for k in range(m):
            a, b = pn[k], nn[k]
            if a is None:
                nx_, ny_, k_ = b[0], b[1], 1.0
            elif b is None:
                nx_, ny_, k_ = a[0], a[1], 1.0
            else:
                dot = a[0] * b[0] + a[1] * b[1]
                k_ = 1.0 / (1 + dot)
                nx_, ny_ = (a[0] + b[0]), (a[1] + b[1])
            o = o0 * seq[k][3]
            P.append((seq[k][0] + nx_ * o * k_, seq[k][1] + ny_ * o * k_, seq[k][2], seq[k][4]))
        for k in range(m - 1):
            a, b = P[k], P[k + 1]
            if a[2] == b[2]:
                if math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-4:
                    tracks.append(dict(x1=a[0], y1=a[1], x2=b[0], y2=b[1], layer=a[2], w=W, net=nets[w]))
            else:
                vias.append(dict(x=a[0], y=a[1], size=VIA, net=nets[w]))
    return tracks, vias, seq


def lay_bundle(bi, laid):
    b = bun[bi]
    n = b["wires"]
    nets = b["nets"]
    ea, eb = b["ends_a"], b["ends_b"]
    pad_net = []
    nid = {nm: i for i, nm in enumerate(B["nets"])}
    for nm in nets:
        pad_net.append(nid.get(nm, -1))
    ca, cb = np.mean(ea, 0), np.mean(eb, 0)
    # mask layers allowed by pins
    def pmask(ends):
        m = 3
        for e in ends:
            mm = 0
            for p in B["pads"]:
                if abs(p[0] - e[0]) < 0.02 and abs(p[1] - e[1]) < 0.02:
                    mm |= p[6]
            m &= mm
        return m
    ma, mb = pmask(ea), pmask(eb)
    la = [L for L in (0, 1) if (ma >> L) & 1]
    lb = [L for L in (0, 1) if (mb >> L) & 1]
    fw, vw = (n - 1) * PITCH + W, (n - 1) * VPITCH + VIA
    mt, mv = build_masks(fw, vw, laid)
    fas = fan_for(ea, nets, pad_net, B["pads"], cb, la, laid, mt)
    fbs = fan_for(eb, nets, pad_net, B["pads"], ca, lb, laid, mt)
    if not fas or not fbs:
        return dict(ok=False, why="fan " + ("a" if not fas else "b"), bi=bi)

    def invs(fa_, fb_):
        d_end = (-fb_["nrm"][0], -fb_["nrm"][1])
        lat_e = (-d_end[1], d_end[0])
        pp = [(e_[0] - fb_["c"][0]) * lat_e[0] + (e_[1] - fb_["c"][1]) * lat_e[1] for e_ in eb]
        od = sorted(range(n), key=lambda i: pp[i])
        re_ = {w: r for r, w in enumerate(od)}
        rk = fa_["rank"]
        return sum(1 for x in range(n) for y in range(x + 1, n) if (rk[x] - rk[y]) * (re_[x] - re_[y]) < 0)

    combos = sorted(((invs(x, y), x["F"] + y["F"], x, y) for x in fas for y in fbs), key=lambda t: (t[0], t[1]))
    path = None
    why = "no path"
    for inv0, _, fa, fb in combos:
        if inv0 > 0:
            why = "twist (mirrored pin order needs a crossing on both exit sides)"
            continue
        nrm_a, nrm_b = fa["nrm"], fb["nrm"]
        sd = DIRS.index(tuple(nrm_a))
        gd = DIRS.index((-nrm_b[0], -nrm_b[1]))
        path = astar(mt, mv, fa["cell"], sd, [fa["layer"]], fb["cell"], gd)
        if path is not None and path[-1][0] in lb:
            break
        path = None
        why = "no path"
    if path is None:
        return dict(ok=False, why=why, bi=bi)
    verts = simplify(path)
    # ranks: at start rank by fa; at end ranks by fb must match the carried order
    rank = fa["rank"]
    tracks, vias, seq = wires_from_path(verts, n, rank, nets, fa, fb)
    # fans: start fan on fa layer, end fan on arrival layer; pin->slot at first/last offset position
    fan_t = []
    for w in range(n):
        pts = fa["fan"][w]
        for q in range(len(pts) - 1):
            fan_t.append(dict(x1=pts[q][0], y1=pts[q][1], x2=pts[q + 1][0], y2=pts[q + 1][1], layer=fa["layer"], w=W, net=nets[w]))
    # end fan: slot = last point of wire w's polyline
    last_layer = path[-1][0]
    ends_slot = {}
    for t in tracks:
        pass
    # recompute slot at end from offsets
    cb_x, cb_y = fb["c"]
    d_end = (-nrm_b[0], -nrm_b[1])
    lat_e = (-d_end[1], d_end[0])
    twist = 0
    pin_proj = [(ceb[0] - cb_x) * lat_e[0] + (ceb[1] - cb_y) * lat_e[1] for ceb in eb]
    order_pin = sorted(range(n), key=lambda i: pin_proj[i])
    rank_end = {w: r for r, w in enumerate(order_pin)}
    inv = sum(1 for x in range(n) for y in range(x + 1, n) if (rank[x] - rank[y]) * (rank_end[x] - rank_end[y]) < 0)
    for w in range(n):
        o = (rank[w] - (n - 1) / 2) * PITCH
        sp = (cb_x + lat_e[0] * o, cb_y + lat_e[1] * o)
        pts = [sp] + ([(eb[w][0] + nrm_b[0] * fb["S"], eb[w][1] + nrm_b[1] * fb["S"])] if fb["S"] else []) + [tuple(eb[w])]
        for q in range(len(pts) - 1):
            fan_t.append(dict(x1=pts[q][0], y1=pts[q][1], x2=pts[q + 1][0], y2=pts[q + 1][1], layer=last_layer, w=W, net=nets[w]))
    nvr = sum(1 for k in range(1, len(verts)) if verts[k][3] and not verts[k - 1][3])
    return dict(ok=True, bi=bi, a=b["a"], b=b["b"], n=n, tracks=tracks + fan_t, vias=vias, via_rows=nvr,
                inversions=inv, fan_a=dict(F=fa["F"], layer=fa["layer"]), fan_b=dict(F=fb["F"], layer=last_layer),
                path=[(round(v[0], 2), round(v[1], 2), v[2]) for v in verts if True])


def main():
    sel = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else BLOCKING
    order = sorted(sel, key=lambda bi: -math.hypot(*(np.mean(bun[bi]["ends_a"], 0) - np.mean(bun[bi]["ends_b"], 0))))
    laid = dict(tracks=[], vias=[])
    res = []
    for bi in order:
        r = lay_bundle(bi, laid)
        res.append(r)
        if r["ok"]:
            laid["tracks"] += r["tracks"]
            laid["vias"] += r["vias"]
        print(bi, bun[bi]["a"], bun[bi]["b"], "ok" if r["ok"] else r.get("why"), r.get("via_rows"), r.get("inversions"), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump(res, open(OUT / "lay.json", "w"))


if __name__ == "__main__":
    main()
