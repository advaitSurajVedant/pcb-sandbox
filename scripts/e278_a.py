"""E278 Part A (informational): merge neighbouring same-part bundles, lay each group as one laned ribbon by grid search.
usage: /usr/bin/python3 scripts/e278_a.py   -> runs/builder/e278/a.json, one summary line per board.
Ribbon = n lanes at pitch pe (wire + clearance), swept as a line of length W perpendicular to travel on a 0.25 mm grid, 8 headings."""
import importlib.util, json, math, sys, heapq
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation
import pcbnew

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = ap; spec.loader.exec_module(ap)
OUT = ROOT / "runs/builder/e278"; OUT.mkdir(parents=True, exist_ok=True)
G = 0.25
tomm = pcbnew.ToMM
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


def centroid(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def part_of(board, x, y):
    best = None
    for p in board.GetPads():
        q = p.GetPosition()
        d = math.hypot(tomm(q.x) - x, tomm(q.y) - y)
        if d < 0.3 and (best is None or d < best[0]):
            best = (d, p.GetParentFootprint().GetReference())
    return best[1] if best else None


def groups_of(board, bundles):
    """union bundles that share a part, sit side by side in its row, same pitch, same far direction, non-crossing far order."""
    info = []
    for i, b in enumerate(bundles):
        ea, eb = b["ends_a"], b["ends_b"]
        info.append(dict(i=i, parts={b["a"]: (ea, eb, b["pitch_a"]), b["b"]: (eb, ea, b["pitch_b"])}))
    par = list(range(len(bundles)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    merged = []
    byp = {}
    for d in info:
        for p in d["parts"]:
            byp.setdefault(p, []).append(d["i"])
    for p, ids in byp.items():
        if len(ids) < 2:
            continue
        for ia in range(len(ids)):
            for ib in range(ia + 1, len(ids)):
                A, B = ids[ia], ids[ib]
                (sa, fa, pa), (sb, fb, pb) = info[A]["parts"][p], info[B]["parts"][p]
                if abs(pa - pb) > 0.1 * max(pa, pb):
                    continue
                gap = min(math.hypot(x[0] - y[0], x[1] - y[1]) for x in sa for y in sb)
                if gap > 3 * max(pa, pb):
                    continue
                ca, cb, fca, fcb = centroid(sa), centroid(sb), centroid(fa), centroid(fb)
                ua = (fca[0] - ca[0], fca[1] - ca[1]); ub = (fcb[0] - cb[0], fcb[1] - cb[1])
                na, nb = math.hypot(*ua), math.hypot(*ub)
                if na < 1e-6 or nb < 1e-6 or (ua[0] * ub[0] + ua[1] * ub[1]) / (na * nb) < 0.7:
                    continue
                # non-crossing: far centroids keep the side order of the near centroids, seen along the mean direction
                ux, uy = ua[0] / na + ub[0] / nb, ua[1] / na + ub[1] / nb
                n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
                side = lambda c: -uy * c[0] + ux * c[1]
                if (side(ca) - side(cb)) * (side(fca) - side(fcb)) <= 0:
                    continue
                par[find(A)] = find(B)
                merged.append((p, A, B))
    gr = {}
    for i in range(len(bundles)):
        gr.setdefault(find(i), []).append(i)
    return list(gr.values()), merged


def build_masks(board, layer_id):
    xs, ys = [], []
    for g in board.GetDrawings():
        if g.GetLayer() == pcbnew.Edge_Cuts:
            b = g.GetBoundingBox(); xs += [tomm(b.GetLeft()), tomm(b.GetRight())]; ys += [tomm(b.GetTop()), tomm(b.GetBottom())]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    return x0, y0, int((x1 - x0) / G) + 1, int((y1 - y0) / G) + 1


def run_board(src, name):
    board = pcbnew.LoadBoard(src)
    bi = ap.parse_board(Path(src))
    bundles = ap.find_bundles(bi, src, ap.ratsnest(bi, max_pads=5000))
    groups, merged = groups_of(board, bundles)
    ns = board.GetDesignSettings().m_NetSettings
    x0, y0, W, H = build_masks(board, 0)
    X0, Y0 = x0, y0
    ridx = lambda x, y: (int(round((y - Y0) / G)), int(round((x - X0) / G)))
    allpads = list(board.GetPads())
    clr_default = 0.2

    def pad_mask(layer, skip_nets, clr):
        m = np.zeros((H, W), bool)
        for p in allpads:
            if not p.IsOnLayer(layer) or p.GetNetCode() in skip_nets:
                continue
            b = p.GetBoundingBox()
            l, r, t, bt = tomm(b.GetLeft()) - clr, tomm(b.GetRight()) + clr, tomm(b.GetTop()) - clr, tomm(b.GetBottom()) + clr
            i0, j0 = ridx(l, t); i1, j1 = ridx(r, bt)
            m[max(i0, 0):max(i1 + 1, 0), max(j0, 0):max(j1 + 1, 0)] = True
        return m
    edge = np.zeros((H, W), bool)
    edge[:6, :] = edge[-6:, :] = True; edge[:, :6] = edge[:, -6:] = True  # 1.5 mm from the bbox of Edge.Cuts
    results = []
    laid_masks = {pcbnew.F_Cu: np.zeros((H, W), bool), pcbnew.B_Cu: np.zeros((H, W), bool)}
    # biggest groups first
    order = sorted(groups, key=lambda g: -sum(bundles[i]["wires"] for i in g))
    for g in order:
        bs = [bundles[i] for i in g]
        n = sum(b["wires"] for b in bs)
        netnames = [nm for b in bs for nm in b["nets"]]
        nc = ns.GetEffectiveNetClass(netnames[0]); w = tomm(nc.GetTrackWidth()) if nc else 0.25
        clr = tomm(nc.GetClearance()) if nc else clr_default
        pe = w + clr
        Wr = (n - 1) * pe + w + 2 * clr
        # shared part: the part with most bundles of the group, else side a of the first
        cnt = {}
        for b in bs:
            cnt[b["a"]] = cnt.get(b["a"], 0) + 1; cnt[b["b"]] = cnt.get(b["b"], 0) + 1
        S = max(cnt, key=lambda k: cnt[k])
        near, far = [], []
        for b in bs:
            if b["a"] == S:
                near += b["ends_a"]; far += b["ends_b"]
            else:
                near += b["ends_b"]; far += b["ends_a"]
        cn, cf = centroid(near), centroid(far)
        D = math.hypot(cf[0] - cn[0], cf[1] - cn[1]); ux, uy = (cf[0] - cn[0]) / max(D, 1e-9), (cf[1] - cn[1]) / max(D, 1e-9)
        # start: leave the shared row's pad field (bbox of the near pads' part) + 1.5; end: 1.5 before the far pads' bbox
        def bbox_exit(pts, sx, sy, dx, dy, ref_pts):
            ref = [p for p in allpads if p.GetParentFootprint().GetReference() in ref_pts]
            return ref
        def far_dist(c, dx, dy, parts):
            ps = [p for p in allpads if p.GetParentFootprint().GetReference() in parts]
            xs_ = [tomm(p.GetPosition().x) for p in ps]; ys_ = [tomm(p.GetPosition().y) for p in ps]
            return xs_, ys_
        fparts = {part_of(board, *e) for e in far} - {None}
        xs_, ys_ = far_dist(cn, ux, uy, {S})
        t_s = 0
        while t_s < D and (min(xs_) - 0.5 <= cn[0] + ux * t_s <= max(xs_) + 0.5 and min(ys_) - 0.5 <= cn[1] + uy * t_s <= max(ys_) + 0.5):
            t_s += 0.25
        t_s += 1.5
        t_e = D
        fxs, fys = far_dist(cf, ux, uy, fparts)
        while t_e > t_s and (min(fxs) - 0.5 <= cn[0] + ux * t_e <= max(fxs) + 0.5 and min(fys) - 0.5 <= cn[1] + uy * t_e <= max(fys) + 0.5):
            t_e -= 0.25
        t_e -= 1.5
        rec = dict(wires=n, bundles=len(g), parts=sorted({S} | fparts), width_mm=round(Wr, 2), run_mm=round(t_e - t_s, 1), nets=n)
        if t_e - t_s < 2.0:
            rec.update(laid=False, why="run_short", short_mm=round(t_e - t_s, 1)); results.append(rec); continue
        s_xy = (cn[0] + ux * t_s, cn[1] + uy * t_s); e_xy = (cn[0] + ux * t_e, cn[1] + uy * t_e)
        skip = {p.GetNetCode() for p in allpads if p.GetNetname() in netnames}
        nlay = None
        why = {}
        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
            for variant in ("full", "no_laid", "edge_only"):
                obst = pad_mask(layer, skip, clr) | edge if variant != "edge_only" else edge.copy()
                if variant == "full":
                    obst = obst | laid_masks[layer]
                path, best = search(obst, Wr, s_xy, e_xy, ridx, X0, Y0)
                if path:
                    break
            if variant == "full" and path:
                # lay it: mark the swept ribbon (width Wr, plus clr) as occupied
                mask = laid_masks[layer]
                for (i, j), d in zip(path, path_dirs(path)):
                    paint(mask, i, j, d, Wr + 2 * clr)
                rec.update(laid=True, layer="F" if layer == pcbnew.F_Cu else "B", length_mm=round(len(path) * G, 1))
                nlay = True
                break
            why[layer] = (variant, best)
        if not nlay:
            vF, bF = why[pcbnew.F_Cu]; vB, bB = why[pcbnew.B_Cu]
            # F/B both failed: reason from the less strict variant that works
            var = vF if vF == vB else (vF if vF != "edge_only" else vB)
            reason = {"no_laid": "other_ribbon", "edge_only": "pad_or_part", "full": "no_path"}[var]
            if var == "full":
                reason = "no_path"
            rec.update(laid=False, why=reason, short_mm=round(min(bF, bB), 1))
        results.append(rec)
    return dict(board=name, bundles=len(bundles), groups=len(groups), merged_pairs=[list(m) for m in merged],
                laid=sum(1 for r in results if r["laid"]), groups_detail=results,
                laid_wires=sum(r["wires"] for r in results if r["laid"]), wires=sum(r["wires"] for r in results))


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
    h = int(width / 2 / G) + 1
    e = np.zeros((2 * h + 3, 2 * h + 3), bool)
    for k in range(-h - 1, h + 2):
        for t in (-0.5, 0, 0.5):
            ii, jj = int(round(h + 1 + py * (k + t))), int(round(h + 1 + px * (k + t)))
            e[ii, jj] = True
    return e


def search(obst, Wr, s_xy, e_xy, ridx, X0, Y0):
    """8-heading grid search; cell free for heading d if the ribbon's perpendicular line there touches no obstacle.
    Returns (path or None, closest approach to the goal in mm)."""
    free = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]
    H, W = obst.shape
    s = ridx(*s_xy); e = ridx(*e_xy)
    if not (0 <= s[0] < H and 0 <= s[1] < W and 0 <= e[0] < H and 0 <= e[1] < W):
        return None, 99.0
    ok_s = any(free[d][s] for d in range(8)); ok_e = any(free[d][e] for d in range(8))
    best = 99.0
    if not ok_s or not ok_e:
        return None, math.hypot(s[0] - e[0], s[1] - e[1]) * G
    pq = [(0.0, s, -1)]; dist = {(s, -1): 0.0}; prev = {}
    goal = None
    while pq:
        c, cell, d0 = heapq.heappop(pq)
        if dist.get((cell, d0), 1e18) < c:
            continue
        hd = math.hypot(cell[0] - e[0], cell[1] - e[1]) * G
        best = min(best, hd)
        if hd <= 0.3:
            goal = (cell, d0); break
        for d, (dx, dy) in enumerate(DIRS):
            ni, nj = cell[0] + dy, cell[1] + dx
            if not (0 <= ni < H and 0 <= nj < W) or not free[d][ni, nj] or not free[d][cell]:
                continue
            step = (1.414 if dx and dy else 1.0) + (0.5 if d0 >= 0 and d != d0 else 0.0)
            nc = c + step
            if nc < dist.get(((ni, nj), d), 1e18):
                dist[((ni, nj), d)] = nc; prev[((ni, nj), d)] = (cell, d0)
                heapq.heappush(pq, (nc, (ni, nj), d))
    if goal is None:
        return None, best
    path = []; k = goal
    while k in prev:
        path.append(k[0]); k = prev[k]
    path.append(s)
    return path[::-1], 0.0


def main():
    res = []
    for pre in ("karabas", "srambo"):
        src = next(p for p in (ROOT / "runs/builder/e270").iterdir() if pre in p.name) / "s0/alone_in.kicad_pcb"
        r = run_board(str(src), pre)
        res.append(r)
        print(pre, "bundles", r["bundles"], "groups", r["groups"], "laid", r["laid"], "wires", r["laid_wires"], "/", r["wires"])
    (OUT / "a.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
