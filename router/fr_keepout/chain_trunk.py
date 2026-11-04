"""E321: lay a bus chain as one trunk per net on ONE layer, path-searched between other nets' pads (needs pcbnew).
    /usr/bin/python3 -m router.fr_keepout.chain_trunk <input.kicad_pcb> <lanes_only.kicad_pcb> <summary.json> [grid_mm]
Chains = E318 bus groups (lane_ribbon_lay.groups_of) merged when they share nets. Per chain and layer (F, B): its nets one by
one, in order across the chain; each net's pins in chain order, each joined to the net's copper so far by A* (trunk + taps).
Walls: other nets' pads inflated by half track + clearance, copper already laid by other nets inflated by track + clearance,
the board edge band, no-track rule areas. A small cost bonus runs beside the previous net's copper. Keeps the layer that
joins more wires. Designer copper is never read."""
import collections, heapq, json, math, sys, time
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation
import pcbnew
from router.fr_keepout import lane_ribbon_lay as L

ap, tomm, mm = L.ap, L.tomm, L.mm
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
MAX_POPS = 600000
import os
PF0 = float(os.environ.get('PF0', '0.6')); PFG = float(os.environ.get('PFG', '1.5'))   # present-use cost: start, growth per pass
CROP = int(os.environ.get('CROP', '160'))   # search window margin in cells around pin and nearest tree cell
NPASS = int(os.environ.get('NPASS', '30'))
LAYERS = os.environ.get('LAYERS', 'B.Cu,F.Cu').split(',')
PLACED = {pcbnew.B_Cu: [], pcbnew.F_Cu: []}   # centres of copper kept so far, per layer
T0 = time.time()
LASTDUMP = {}
PERWIRE = os.environ.get('PERWIRE') == '1'   # E322 s2: each pin picks its layer inside the negotiation


def disk(r):
    n = int(math.ceil(r))
    k = np.arange(-n, n + 1)
    return (k[:, None] ** 2 + k[None, :] ** 2) < r * r - 1e-6


def astar(cost, sources, goal, G, MAXP=MAX_POPS):
    """cost: HxW float32 (inf = wall); sources: list of cells; goal cell. Returns cell path from a source to goal or None."""
    H, W = cost.shape
    gi, gj = goal
    if not np.isfinite(cost[gi, gj]):
        return None, "goal_blocked"
    dist = np.full((H, W), np.inf, np.float32)
    prev = {}
    pq = []
    for s in sources:
        if np.isfinite(cost[s]):
            dist[s] = 0
            heapq.heappush(pq, (math.hypot(s[0] - gi, s[1] - gj), 0.0, s))
    if not pq:
        return None, "source_blocked"
    pops = 0
    while pq:
        f, c, cell = heapq.heappop(pq)
        if c > dist[cell]:
            continue
        if cell == goal:
            path = [cell]
            while cell in prev:
                cell = prev[cell]; path.append(cell)
            return path[::-1], "ok"
        pops += 1
        if pops > MAXP:
            return None, "pops"
        ci, cj = cell
        for dx, dy in DIRS:
            ni, nj = ci + dy, cj + dx
            if 0 <= ni < H and 0 <= nj < W:
                cc = cost[ni, nj]
                if cc == np.inf:
                    continue
                if dx and dy and (cost[ci, nj] == np.inf or cost[ni, cj] == np.inf):
                    continue   # no corner cutting
                nc = c + (1.414 if dx and dy else 1.0) * cc
                if nc < dist[ni, nj]:
                    dist[ni, nj] = nc; prev[(ni, nj)] = cell
                    a, b = abs(ni - gi), abs(nj - gj)
                    heapq.heappush(pq, (nc + 1.3 * (max(a, b) + 0.414 * min(a, b)), nc, (ni, nj)))
    ii, jj = np.nonzero(np.isfinite(dist))
    return None, "no_path:reached=%d bbox=%d-%d,%d-%d goal=%s" % (pops, ii.min(), ii.max(), jj.min(), jj.max(), goal)


import ctypes
_lib = ctypes.CDLL(str(Path(__file__).with_name("astar_grid.so")))   # scripts/build_astar.sh
_lib.astar_grid.restype = ctypes.c_int
_lib.astar_grid.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                            ctypes.c_float, ctypes.c_void_p, ctypes.c_int, ctypes.c_long, ctypes.c_void_p]
_P = np.ctypeslib.ndpointer


def astar(cost, sources, goal, G, MAXP=int(os.environ.get("POPS", "1500000"))):
    """C++ version (same contract as astar_py): cost HxW float32, inf = wall; returns (cell path, status)."""
    H, W = cost.shape
    c = np.ascontiguousarray(cost, dtype=np.float32)
    src = np.array([i * W + j for i, j in sources], dtype=np.int32)
    out = np.zeros(H * W if H * W < 2_000_000 else 2_000_000, dtype=np.int32)
    popped = ctypes.c_long(0)
    n = _lib.astar_grid(c.ctypes.data_as(ctypes.c_void_p), H, W, src.ctypes.data_as(ctypes.c_void_p), len(src),
                        int(goal[0]), int(goal[1]), ctypes.c_float(1.2), out.ctypes.data_as(ctypes.c_void_p), len(out),
                        ctypes.c_long(MAXP), ctypes.byref(popped))
    if n > 0:
        return [(int(v) // W, int(v) % W) for v in out[:n]], "ok"
    return None, {-1: "no_path", -2: "pops", -3: "blocked"}[n] + ":%d" % popped.value


def main():
    src, dst, outj = sys.argv[1], sys.argv[2], sys.argv[3]
    G = float(sys.argv[4]) if len(sys.argv) > 4 else 0.1
    NMAX = int(sys.argv[5]) if len(sys.argv) > 5 else 999   # debug: only the first NMAX nets of a chain
    board = pcbnew.LoadBoard(src)
    bi = ap.parse_board(Path(src))
    bundles = ap.find_bundles(bi, src, ap.ratsnest(bi, max_pads=5000))
    groups = L.groups_of(bundles)
    order = sorted(groups, key=lambda g: -sum(bundles[i]["wires"] for i in g))
    E = json.load(open(os.environ.get("LANES", "runs/builder/e318/lanes.json")))["groups"]   # E318's per-group verdicts (same order)
    pads = list(board.GetPads())
    ns = board.GetDesignSettings().m_NetSettings

    def pad_at(x, y):
        best = None
        for p in pads:
            q = p.GetPosition()
            d = math.hypot(tomm(q.x) - x, tomm(q.y) - y)
            if d < 0.3 and p.GetNetCode() != 0 and (best is None or d < best[0]):
                best = (d, p)
        return best[1] if best else None

    recs = []
    for gi, (g, rec) in enumerate(zip(order, E)):
        S = rec.get("part")
        uw, seen = [], set()
        for i in g:
            b = bundles[i]
            na, fa = (b["ends_a"], b["ends_b"]) if b["a"] == S else (b["ends_b"], b["ends_a"])
            for ne, fe in zip(na, fa):
                p, q = pad_at(*ne), pad_at(*fe)
                if p is None or q is None or p.GetNetCode() != q.GetNetCode() or p.GetNetCode() in seen:
                    continue
                seen.add(p.GetNetCode()); uw.append((p, q))
        recs.append((gi, rec, uw))
    par = list(range(len(recs)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    byn = collections.defaultdict(list)
    for gi, rec, uw in recs:
        for p, q in uw:
            byn[p.GetNetCode()].append(gi)
    for gl in byn.values():
        for x in gl[1:]:
            par[find(x)] = find(gl[0])
    chains = collections.defaultdict(list)
    for gi, rec, uw in recs:
        if rec.get("why") in ("short_blocked", "no_path") and not rec.get("laid"):
            chains[find(gi)].append(gi)

    xs, ys = [], []
    for g in board.GetDrawings():
        if g.GetLayer() == pcbnew.Edge_Cuts:
            b = g.GetBoundingBox(); xs += [tomm(b.GetLeft()), tomm(b.GetRight())]; ys += [tomm(b.GetTop()), tomm(b.GetBottom())]
    X0, Y0, X1, Y1 = min(xs), min(ys), max(xs), max(ys)
    rules = []
    for z in board.Zones():
        if z.GetIsRuleArea() and z.GetDoNotAllowTracks():
            bb = z.GetBoundingBox()
            rules.append((z, [tomm(bb.GetLeft()), tomm(bb.GetTop()), tomm(bb.GetRight()), tomm(bb.GetBottom())]))
    pre_tracks = len(list(board.GetTracks()))

    out = dict(chains=[], pre_tracks=pre_tracks, grid=G)
    placed = []   # (layer, net, pts) for export
    tot = collections.Counter()
    for ck, gis in sorted(chains.items(), key=lambda kv: -sum(len(recs[g][2]) for g in kv[1])):
        nets = collections.OrderedDict()   # netcode -> set of pads
        why = {}
        for g in gis:
            for p, q in recs[g][2]:
                nets.setdefault(p.GetNetCode(), {})[id(p)] = p
                nets[p.GetNetCode()][id(q)] = q
                why.setdefault(p.GetNetCode(), recs[g][1]["why"])
        allp = [p for d in nets.values() for p in d.values()]
        if sum(len(g_) for g_ in [recs[g][2] for g in gis]) < 2:
            continue
        px = np.array([[tomm(p.GetPosition().x), tomm(p.GetPosition().y)] for p in allp])
        c0 = px.mean(0)
        u, s, vt = np.linalg.svd(px - c0)
        ax = vt[0]; nrm = np.array([-ax[1], ax[0]])
        w0 = next(iter(nets))
        nc = ns.GetEffectiveNetClass(board.FindNet(w0).GetNetname())
        w, clr = tomm(nc.GetTrackWidth()), tomm(nc.GetClearance())
        mar = 4.0
        wx0, wy0 = max(px[:, 0].min() - mar, X0), max(px[:, 1].min() - mar, Y0)
        wx1, wy1 = min(px[:, 0].max() + mar, X1), min(px[:, 1].max() + mar, Y1)
        wx0 = px[0, 0] - math.floor((px[0, 0] - wx0) / G) * G   # grid origin on a pad centre: 2.54 mm rows fall on grid
        wy0 = px[0, 1] - math.floor((px[0, 1] - wy0) / G) * G
        H, W = int((wy1 - wy0) / G) + 1, int((wx1 - wx0) / G) + 1
        cell = lambda x, y: (int(round((y - wy0) / G)), int(round((x - wx0) / G)))
        ctr = lambda i, j: (float(wx0 + j * G), float(wy0 + i * G))
        mpad = w / 2 + clr + 0.0005
        print("chain %s w=%.3f clr=%.3f grid %dx%d" % (ck, w, clr, H, W), file=sys.stderr, flush=True)
        mtrk = (w + clr + 0.0005) / G   # cells closer than this to other-net copper are walls (float radius)
        edge = np.zeros((H, W), bool)
        e = int((w / 2 + clr + 0.05) / G) + 1
        for (a0, a1, b0, b1) in ((0, H, 0, 0), ):
            pass
        # edge band only where the window touches the board edge
        if wy0 <= Y0 + 1e-6: edge[:e, :] = True
        if wx0 <= X0 + 1e-6: edge[:, :e] = True
        if wy1 >= Y1 - 1e-6: edge[-e:, :] = True
        if wx1 >= X1 - 1e-6: edge[:, -e:] = True
        res = {}
        LT = [x for x in (("B.Cu", pcbnew.B_Cu), ("F.Cu", pcbnew.F_Cu)) if x[0] in LAYERS]
        for grp in ([LT] if PERWIRE else [[x] for x in LT]):
            lname = "+".join(g_[0] for g_ in grp)
            LY = []
            for (ln_, lid) in grp:
                cover = np.zeros((H, W), np.int16)
                padcov = {}
                for p in pads:
                    if not p.IsOnLayer(lid):
                        continue
                    bb = p.GetBoundingBox()
                    # cells whose centre lies strictly inside the inflated pad box
                    j0 = int(math.ceil((tomm(bb.GetLeft()) - mpad - wx0) / G + 1e-6)); j1 = int(math.floor((tomm(bb.GetRight()) + mpad - wx0) / G - 1e-6))
                    i0 = int(math.ceil((tomm(bb.GetTop()) - mpad - wy0) / G + 1e-6)); i1 = int(math.floor((tomm(bb.GetBottom()) + mpad - wy0) / G - 1e-6))
                    i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, H - 1), min(j1, W - 1)
                    if i0 > i1 or j0 > j1:
                        continue
                    cover[i0:i1 + 1, j0:j1 + 1] += 1
                    padcov.setdefault(p.GetNetCode(), []).append((i0, j0, i1, j1))
                rule = np.zeros((H, W), bool)
                for z, bx in rules:
                    if z.GetLayerSet().Contains(lid):
                        i0, j0 = cell(bx[0], bx[1]); i1, j1 = cell(bx[2], bx[3])
                        rule[max(i0, 0):max(i1 + 1, 0), max(j0, 0):max(j1 + 1, 0)] = True
                laid = np.zeros((H, W), bool)     # inflated copper of nets laid before
                if PLACED[lid]:   # copper of earlier chains on this layer
                    pp = np.array(PLACED[lid])
                    ii = np.rint((pp[:, 1] - wy0) / G).astype(int); jj = np.rint((pp[:, 0] - wx0) / G).astype(int)
                    ok_ = (ii >= -20) & (ii < H + 20) & (jj >= -20) & (jj < W + 20)
                    pm = np.zeros((H + 40, W + 40), bool)
                    pm[ii[ok_] + 20, jj[ok_] + 20] = True
                    laid |= binary_dilation(pm, structure=disk(mtrk + 1.0))[20:H + 20, 20:W + 20]
                LY.append(dict(lid=lid, cover=cover, padcov=padcov, rule=rule, laid=laid))
            NL = len(LY)
            # E322: negotiated congestion (PathFinder), per layer grids. Every pass re-lays every net of the chain; a cell inside
            # another net's inflated copper costs pf*count more (pf grows each pass) plus a history cost for cells that stayed shared.
            # E322 s2 (PERWIRE): each pin joins the net's copper on whichever of its layers is cheaper; no vias (a pin joins a layer only
            # if its pad is on it; through-hole pads seed both layers).
            ordn = sorted(nets, key=lambda n_: float(np.mean([(tomm(p.GetPosition().x) - c0[0]) * nrm[0] + (tomm(p.GetPosition().y) - c0[1]) * nrm[1] for p in nets[n_].values()])))
            nets_ord = ordn[:NMAX]
            blk = {}
            for n_ in nets_ord:
                bl = []
                for ly in LY:
                    own = np.zeros((H, W), np.int16)
                    for (i0, j0, i1, j1) in ly["padcov"].get(n_, []):
                        own[i0:i1 + 1, j0:j1 + 1] += 1
                    bl.append(((ly["cover"] - own) > 0) | edge | ly["rule"] | ly["laid"])
                blk[n_] = bl
            infl = {n_: [np.zeros((H, W), bool) for _ in LY] for n_ in nets_ord}
            cnt = [np.zeros((H, W), np.int16) for _ in LY]
            hist = [np.zeros((H, W), np.float32) for _ in LY]
            dsk = disk(mtrk)

            def lay_net(n_, pf):
                pl = list(nets[n_].values())
                costs = []
                for k in range(NL):
                    cst = (1.0 + pf * cnt[k] + hist[k]).astype(np.float32)   # cnt already has this net's own footprint removed
                    cst[blk[n_][k]] = np.inf
                    costs.append(cst)
                pl.sort(key=lambda p: (tomm(p.GetPosition().x) - c0[0]) * ax[0] + (tomm(p.GetPosition().y) - c0[1]) * ax[1])
                trees = [[] for _ in LY]; masks = [np.zeros((H, W), bool) for _ in LY]; segs = []; done = []; fl = collections.Counter()
                for p in pl:
                    ks = [k for k in range(NL) if p.IsOnLayer(LY[k]["lid"])]
                    if not ks:
                        continue
                    pc = cell(tomm(p.GetPosition().x), tomm(p.GetPosition().y))
                    if not (0 <= pc[0] < H and 0 <= pc[1] < W):
                        fl["outside"] += 1; continue
                    if not done:
                        seeded = False
                        for k in ks:
                            if np.isfinite(costs[k][pc]):
                                trees[k] = [pc]; masks[k][pc] = True; seeded = True
                        if seeded:
                            done.append(p)
                        else:
                            fl["pin_blocked"] += 1
                        continue
                    best_ = None
                    for k in ks:
                        if not trees[k]:
                            continue
                        ta = np.array(trees[k])
                        near = ta[np.argmin(np.maximum(abs(ta[:, 0] - pc[0]), abs(ta[:, 1] - pc[1])))]
                        Mg = CROP
                        ci0, ci1 = max(min(near[0], pc[0]) - Mg, 0), min(max(near[0], pc[0]) + Mg + 1, H)
                        cj0, cj1 = max(min(near[1], pc[1]) - Mg, 0), min(max(near[1], pc[1]) + Mg + 1, W)
                        sub = costs[k][ci0:ci1, cj0:cj1]
                        srcs = [(a - ci0, b - cj0) for a, b in trees[k] if ci0 <= a < ci1 and cj0 <= b < cj1]
                        path, st = astar(sub, srcs, (pc[0] - ci0, pc[1] - cj0), G)
                        if path is None:
                            fl[st.split(":")[0]] += 1; continue
                        path = [(a + ci0, b + cj0) for a, b in path]
                        pcost = float(sum(costs[k][c] for c in path))
                        if best_ is None or pcost < best_[0]:
                            best_ = (pcost, k, path)
                    if best_ is None:
                        continue
                    _, k, path = best_
                    for c in path:
                        masks[k][c] = True
                    trees[k] = list(set(trees[k]) | set(path))
                    for k2 in ks:   # a through-hole pin also joins the other layer's copper (seed)
                        if k2 != k and np.isfinite(costs[k2][pc]) and pc not in trees[k2]:
                            trees[k2].append(pc); masks[k2][pc] = True
                    segs.append((k, path)); done.append(p)
                pinlay = {id(p): [k for k in range(NL) if masks[k][cell(tomm(p.GetPosition().x), tomm(p.GetPosition().y))]] for p in done
                          if 0 <= cell(tomm(p.GetPosition().x), tomm(p.GetPosition().y))[0] < H and 0 <= cell(tomm(p.GetPosition().x), tomm(p.GetPosition().y))[1] < W}
                return done, segs, masks, fl, pinlay

            def score_of(reached):
                s = 0
                for g in gis:
                    for p, q in recs[g][2]:
                        dn = {id(x) for x in reached.get(p.GetNetCode(), [])}
                        if id(p) in dn and id(q) in dn and len(dn) > 1:
                            s += 1
                return s

            def conflicts(n_, got_, totals):
                return [got_[n_][2][k] & ((totals[k] - infl[n_][k]) > 0) for k in range(NL)]

            best = None; stale = 0; npass = 0; hist_log = []
            for ps in range(NPASS):
                npass = ps + 1
                pf = min(PF0 * PFG ** ps, 200.0)
                got = {}
                for n_ in nets_ord:
                    for k in range(NL):
                        cnt[k] -= infl[n_][k].astype(np.int16)
                    done, segs, masks, fl, pinlay = lay_net(n_, pf)
                    infl[n_] = [binary_dilation(masks[k], structure=dsk) if masks[k].any() else np.zeros((H, W), bool) for k in range(NL)]
                    for k in range(NL):
                        cnt[k] += infl[n_][k].astype(np.int16)
                    got[n_] = (done, segs, masks, fl, pinlay)
                confl = {n_: conflicts(n_, got, cnt) for n_ in nets_ord}
                nconf = int(sum(c.sum() for cl in confl.values() for c in cl))
                if os.environ.get('DUMP') and NL == 1:
                    pairs = collections.Counter(); zone = collections.Counter(); cells = []
                    pxy = {n_: np.array([[tomm(q.GetPosition().x), tomm(q.GetPosition().y)] for q in nets[n_].values()]) for n_ in nets_ord}
                    allxy = np.array([[tomm(q.GetPosition().x), tomm(q.GetPosition().y)] for q in allp])
                    for n_, cl in confl.items():
                        for (i_, j_) in np.argwhere(cl[0]):
                            oth = [m_ for m_ in nets_ord if m_ != n_ and infl[m_][0][i_, j_]]
                            for m_ in oth:
                                if n_ < m_: pairs[(n_, m_)] += 1
                            x_, y_ = ctr(i_, j_)
                            dmin = min(np.hypot(*(pxy[k_] - [x_, y_]).T).min() for k_ in [n_] + oth)
                            ndist = np.hypot(*(allxy - [x_, y_]).T)
                            z_ = 'pin_escape' if dmin <= 1.0 else ('pad_gap' if (ndist <= 1.9).sum() >= 2 else 'open_field')
                            zone[z_] += 1; cells.append((x_, y_, z_))
                    LASTDUMP[(ck, lname)] = dict(pass_=ps, shared=nconf, zone=dict(zone), pairs=[(int(a_), int(b_), v) for (a_, b_), v in pairs.most_common(10)], cells=cells)
                for cl in confl.values():
                    for k in range(NL):
                        if cl[k].any():
                            hist[k][binary_dilation(cl[k], structure=np.ones((3, 3), bool))] += 1.0
                # legal repair: drop the net with most conflict cells until none (dropped wires stay open)
                live = [n_ for n_ in nets_ord if any(m.any() for m in got[n_][2])]
                while True:
                    tot_l = [np.zeros((H, W), np.int16) for _ in LY]
                    for n_ in live:
                        for k in range(NL):
                            tot_l[k] += infl[n_][k].astype(np.int16)
                    cn = {n_: int(sum(c.sum() for c in conflicts(n_, got, tot_l))) for n_ in live}
                    worst = max(cn, key=cn.get) if cn else None
                    if worst is None or cn[worst] == 0:
                        break
                    live.remove(worst)
                reached = {n_: got[n_][0] for n_ in live}
                sc = score_of(reached)
                hist_log.append((ps, nconf, len(live), sc))
                fl_all = collections.Counter()
                for n_ in nets_ord:
                    fl_all.update(got[n_][3])
                print("  pass %d pf=%.1f shared_cells=%d nets kept %d/%d wires %d fails %s t=%.0fs" % (ps, pf, nconf, len(live), len(nets_ord), sc, dict(fl_all), time.time() - T0), file=sys.stderr, flush=True)
                if best is None or sc > best[0]:
                    best = (sc, ps, nconf, {n_: got[n_] for n_ in live}, reached); stale = 0
                else:
                    stale += 1
                if nconf == 0 or stale >= 3:
                    break
            fails = collections.Counter()
            for n_, g_ in best[3].items():
                fails.update(g_[3])
            reached_pins = best[4]
            tracks = [(n_, [(LY[k]["lid"], path) for k, path in g_[1]], {pid: [LY[k]["lid"] for k in ks_] for pid, ks_ in g_[4].items()})
                      for n_, g_ in best[3].items() if len(g_[0]) > 1 or g_[1]]
            nets_full = sum(1 for n_, g_ in best[3].items() if len(g_[0]) == len(nets[n_]))
            passes_info = dict(passes=npass, best_pass=best[1], log=hist_log)
            # wires: pair (p,q) laid when both reached
            wl = collections.Counter(); wt = collections.Counter()
            for g in gis:
                for p, q in recs[g][2]:
                    wt[recs[g][1]["why"]] += 1
                    dn = {id(x) for x in reached_pins.get(p.GetNetCode(), [])}
                    if id(p) in dn and id(q) in dn and len(dn) > 1:
                        wl[recs[g][1]["why"]] += 1
            res[lname] = dict(wires_laid=dict(wl), wires=dict(wt), nets_full=nets_full, nets=len(nets), fails=dict(fails),
                              tracks=tracks, reached=reached_pins, **passes_info)
            print("chain %s %s laid %s of %s full %d/%d fails %s t=%.0fs" % (ck, lname, dict(wl), dict(wt), nets_full, len(nets), dict(fails), time.time() - T0), file=sys.stderr, flush=True)
        best = max(res, key=lambda k_: sum(res[k_]["wires_laid"].values()))
        r = res[best]
        # emit tracks of the best layer group
        for n_, segs, pinl in r["tracks"]:
            for lid_, path in segs:
                pts = [ctr(*c) for c in path]
                for a_, b_ in zip(pts, pts[1:]):
                    PLACED[lid_] += [a_, ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)]
                PLACED[lid_].append(pts[-1])
                # collapse collinear
                keep = [pts[0]]
                dirs = [(path[k + 1][0] - path[k][0], path[k + 1][1] - path[k][1]) for k in range(len(path) - 1)]
                for k in range(1, len(dirs)):
                    if dirs[k] != dirs[k - 1]:
                        keep.append(pts[k])
                keep.append(pts[-1])
                for a_, b_ in zip(keep, keep[1:]):
                    t = pcbnew.PCB_TRACK(board)
                    t.SetStart(pcbnew.VECTOR2I(mm(a_[0]), mm(a_[1]))); t.SetEnd(pcbnew.VECTOR2I(mm(b_[0]), mm(b_[1])))
                    t.SetWidth(mm(w)); t.SetLayer(lid_); t.SetNetCode(n_); board.Add(t)
            # stubs pad-centre -> its cell centre, on each layer the pin's cell is copper on
            for p in r["reached"][n_]:
                c = cell(tomm(p.GetPosition().x), tomm(p.GetPosition().y))
                a_ = (tomm(p.GetPosition().x), tomm(p.GetPosition().y)); b_ = ctr(*c)
                if math.hypot(a_[0] - b_[0], a_[1] - b_[1]) > 1e-4:
                    for lid_ in pinl.get(id(p), []):
                        t = pcbnew.PCB_TRACK(board)
                        t.SetStart(pcbnew.VECTOR2I(mm(a_[0]), mm(a_[1]))); t.SetEnd(pcbnew.VECTOR2I(mm(b_[0]), mm(b_[1])))
                        t.SetWidth(mm(w)); t.SetLayer(lid_); t.SetNetCode(n_); board.Add(t)
        for k_ in res:
            for kk in ("tracks", "reached", "lid"):
                res[k_].pop(kk, None)
        out["chains"].append(dict(chain=ck, groups=gis, nets=len(nets), kept=best, per_layer=res))
        for k_, v in r["wires_laid"].items():
            tot["laid_" + k_] += v
        for k_, v in r["wires"].items():
            tot["wires_" + k_] += v
        tot["nets_full"] += r["nets_full"]; tot["nets"] += r["nets"]
    out["totals"] = dict(tot)
    if LASTDUMP:
        json.dump({'%s|%s' % k: v for k, v in LASTDUMP.items()}, open(os.environ['DUMP'], 'w'))
    pcbnew.SaveBoard(dst, board)
    json.dump(out, open(outj, "w"), indent=1)
    print(json.dumps(out["totals"]))


if __name__ == "__main__":
    main()
