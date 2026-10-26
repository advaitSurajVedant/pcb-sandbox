"""E083: grouped-via finisher (opt-in; nothing else imports it).

    python3 -m router.finish.grouped_vias <routed.kicad_pcb> <input.kicad_pcb> <out.kicad_pcb> --arm grouped|alone
        [--autopsy-json <list json>] [--site-score plain|learned] [--budget 500] [--summary <json>]

On a routed board, takes the open connections of class "via" (tools/autopsy.py) and closes them with vias placed by
the finisher and one-layer wire halves routed around the fixed copper (grid A*, the autopsy's owner grids, so clearance
is the board's own).
  alone   : connections in turn; each picks its own best via site(s), routes, stamps its copper, next one.
  grouped : sites of ALL connections are chosen first, jointly: minimum centre spacing = via + clearance, a bonus for
            sites that share a row or column with a chosen one; every chosen via is stamped into the grid before any
            half is routed, so no via blocks another connection's half; then each connection is routed as pad ->
            via (on the layer of the pad), via -> pad (another layer). Where both pads are on the same layer
            (2-layer boards) a connection takes two vias and a middle run on another layer.
A connection is kept only if all its pieces fit. Writes the board by appending segments and vias to the text.
"""
import argparse
import heapq
import json
import math
import re
import sys
import time
import uuid
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import autopsy as A  # noqa: E402

S2 = math.sqrt(2.0)
TRIES = 24


# ---------------------------------------------------------------- grid helpers
class Field:
    """One width group: the autopsy Grid plus stamping and single-layer A*."""

    def __init__(self, b, rules, width):
        probe = A.Grid(b, rules["clearance"], width, rules["via"], rules["edge_clearance"])
        # inflate by half a cell so a path between free cell centres keeps its clearance
        self.g = A.Grid(b, rules["clearance"], width + probe.g, rules["via"], rules["edge_clearance"], pitch=probe.g)
        self.b, self.w, self.rules = b, width, rules
        self.nl = len(b["layers"])
        g = self.g
        self.rt = rules["clearance"] + (width + g.g) / 2
        self.rv = rules["clearance"] + rules["via"] / 2
        self.vsp = rules["via"] + rules["clearance"] + 0.05   # minimum centre spacing between vias of two nets

    def xy(self, gy, gx):
        return self.g.x0 + gx * self.g.g, self.g.y0 + gy * self.g.g

    def stamp_track(self, k, L, x1, y1, x2, y2):
        g = self.g
        g._capsule([g.full[L]], k, x1, y1, x2, y2, self.w / 2 + self.g.g / 2 + self.rt)
        g._capsule([g.vfull], k, x1, y1, x2, y2, self.w / 2 + self.g.g / 2 + self.rv)

    def stamp_via(self, k, x, y):
        g = self.g
        g._disk(g.full, k, x, y, self.rules["via"] / 2 + self.rt)
        g._disk([g.vfull], k, x, y, self.rules["via"] / 2 + self.rv)

    def free_via_cells(self, k, win):
        gy0, gy1, gx0, gx1 = win
        v = self.g.vfull[gy0:gy1 + 1, gx0:gx1 + 1]
        return (v == 0) | (v == k)

    def route(self, k, L, p, q, margin=5.0, max_exp=250000):
        """A* on layer L from point p to point q (mm) through cells free for net k. Returns a polyline [(x, y)] or None."""
        g = self.g
        (ay, ax), (by, bx) = g.cell(*p), g.cell(*q)
        m = int(margin / g.g)
        gy0, gy1 = max(0, min(ay, by) - m), min(g.H - 1, max(ay, by) + m)
        gx0, gx1 = max(0, min(ax, bx) - m), min(g.W - 1, max(ax, bx) + m)
        sub = g.full[L][gy0:gy1 + 1, gx0:gx1 + 1]
        free = ((sub == 0) | (sub == k))
        h, w = free.shape
        sy, sx, ty, tx = ay - gy0, ax - gx0, by - gy0, bx - gx0
        # open the end cells and a one-cell ring around the pad centre so the pad's own copper does not trap us
        for (cy, cx) in ((sy, sx), (ty, tx)):
            free[max(0, cy - 1):cy + 2, max(0, cx - 1):cx + 2] |= (sub[max(0, cy - 1):cy + 2, max(0, cx - 1):cx + 2] != -1)
            free[cy, cx] = True
        fl = free.ravel().tolist()
        start, goal = sy * w + sx, ty * w + tx
        INF = 1e18
        gs = {start: 0.0}
        par = {}
        heap = [(0.0, start)]
        done = set()
        exp = 0
        steps = ((-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
                 (-1, -1, S2), (-1, 1, S2), (1, -1, S2), (1, 1, S2))
        while heap:
            f, c = heapq.heappop(heap)
            if c == goal:
                break
            if c in done:
                continue
            done.add(c)
            exp += 1
            if exp > max_exp:
                return None
            cy, cx = divmod(c, w)
            gc = gs[c]
            for dy, dx, cost in steps:
                ny, nx = cy + dy, cx + dx
                if ny < 0 or nx < 0 or ny >= h or nx >= w:
                    continue
                n = ny * w + nx
                if not fl[n] or n in done:
                    continue
                if dy and dx and not (fl[cy * w + nx] and fl[ny * w + cx]):
                    continue
                ng = gc + cost
                if ng < gs.get(n, INF):
                    gs[n] = ng
                    par[n] = c
                    ddx, ddy = abs(nx - tx), abs(ny - ty)
                    hh = (ddx + ddy) + (S2 - 2) * min(ddx, ddy)
                    heapq.heappush(heap, (ng + hh, n))
        else:
            return None
        if goal not in par and start != goal:
            return None
        cells = [goal]
        while cells[-1] != start:
            cells.append(par[cells[-1]])
        cells.reverse()
        pts = []
        for c in cells:
            cy, cx = divmod(c, w)
            pts.append(self.xy(cy + gy0, cx + gx0))
        # exact end points, then merge collinear steps
        pts = [tuple(p)] + pts[1:-1] + [tuple(q)] if len(pts) > 2 else [tuple(p), tuple(q)]
        out = [pts[0]]
        for i in range(1, len(pts) - 1):
            a, bb, c = out[-1], pts[i], pts[i + 1]
            if abs((bb[0] - a[0]) * (c[1] - bb[1]) - (bb[1] - a[1]) * (c[0] - bb[0])) > 1e-6:
                out.append(bb)
        out.append(pts[-1])
        return out


# ---------------------------------------------------------------- candidate sites
def candidates(F, k, p, q, band, limit, near=None):
    """Via sites (cell centres, mm) near the line p-q, best first: [(score, x, y)]. near=(point, radius) restricts to a disc."""
    if CHOOSER is not None and CUR is not None:     # E126 --via-spots learned
        return CHOOSER(F, k, p, q, band, limit, near, CUR)
    g = F.g
    x0, x1 = min(p[0], q[0]) - band, max(p[0], q[0]) + band
    y0, y1 = min(p[1], q[1]) - band, max(p[1], q[1]) + band
    (cy0, cx0), (cy1, cx1) = g.cell(x0, y0), g.cell(x1, y1)
    win = (cy0, cy1, cx0, cx1)
    ok = F.free_via_cells(k, win)
    ys, xs = np.nonzero(ok)
    X = g.x0 + (xs + cx0) * g.g
    Y = g.y0 + (ys + cy0) * g.g
    L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1e-9
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    t = (X - p[0]) * ux + (Y - p[1]) * uy
    d = np.abs(-(X - p[0]) * uy + (Y - p[1]) * ux)
    sel = (d <= band) & (t >= -band) & (t <= L + band)
    if near is not None:
        sel &= (np.hypot(X - near[0][0], Y - near[0][1]) <= near[1])
    X, Y = X[sel], Y[sel]
    sc = np.hypot(X - p[0], Y - p[1]) + np.hypot(X - q[0], Y - q[1])
    # thin to a coarse lattice of one candidate per 0.25 mm square, keeping the best of each
    order = np.argsort(sc)
    seen, out = set(), []
    for i in order:
        key = (int(X[i] / 0.25), int(Y[i] / 0.25))
        if key in seen:
            continue
        seen.add(key)
        out.append((float(sc[i] - L), float(X[i]), float(Y[i])))
        if len(out) >= (limit * 6 if LEARNED else limit):
            break
    if LEARNED and out:
        ps = [_learned_p(F.b["nets"][k], x, y) for _, x, y in out]
        pm = max(ps) or 1.0
        out = [o for _, o in sorted(zip([o[0] - LEARNED_W * pp / pm for o, pp in zip(out, ps)], out), key=lambda t: t[0])][:limit]
    return out


CHOOSER = None      # E126: learned via-spot chooser (router.learn.viaspot.chooser.chooser); None = plain rule
CUR = None          # the connection being solved (set in _solve)
LEARNED = None      # E084: {"grid", "nets"} cache from scripts/e084_cache.py when --site-score learned
LEARNED_W = 3.0     # mm of detour one unit of normalised via probability is worth


def _learned_p(net, x, y):
    """Network via probability at (x, y) for this net: max over the 3x3 tiles around it (0 when no crop covers it)."""
    d = LEARNED["nets"].get(net)
    if d is None:
        return 0.0
    g = LEARNED["grid"]
    ox, oy, S, k, p = d
    i, j = int((x - g["x0"]) / g["T"]), int((y - g["y0"]) / g["T"])
    c, r = (i - ox) // k, (j - oy) // k
    if not (0 <= c < 64 and 0 <= r < 64):
        return 0.0
    return float(p[max(0, r - 1):r + 2, max(0, c - 1):c + 2].max())


# ---------------------------------------------------------------- the finisher
class Conn:
    def __init__(self, d, k, pa, pb, la, lb):
        self.d, self.k, self.a, self.b = d, k, tuple(d["a"]), tuple(d["b"])
        self.pa, self.pb, self.la, self.lb = pa, pb, la, lb
        self.len = d["length"]
        self.pieces = None    # [(layer, [(x,y)...])]
        self.vias = []
        self.reason = ""
        self.how = ""
        self.how = ""


def pad_layers(p, nl):
    return [L for L in range(nl) if p[6] & (1 << L)]


def plan_options(c, nl):
    """Layer plans: (layers of the pieces) for one via (two pieces) or two vias (three pieces)."""
    la, lb = c.la, c.lb
    plans = []
    for x in la:
        for y in lb:
            if x != y:
                plans.append((x, y))
    if not plans:
        for x in la:
            for y in lb:
                if x == y:
                    for m in range(nl):
                        if m != x:
                            plans.append((x, m, y))
    return plans


def conflicts(sites, x, y, k, sp):
    for (sx, sy, sk) in sites:
        if sk != k and math.hypot(sx - x, sy - y) < sp:
            return True
    return False


def row_bonus(sites, x, y, k, step):
    for (sx, sy, sk) in sites:
        if sk == k:
            continue
        if (abs(sx - x) < 0.06 or abs(sy - y) < 0.06) and math.hypot(sx - x, sy - y) < 4 * step:
            return 0.8
    return 0.0


def effective_clearance(routed, inp, base):
    """The gap the finisher keeps: the largest of the autopsy's, the net class's (.kicad_pro beside the board) and the
    board's pad_to_mask_clearance (a track inside another net's mask opening is a solder_mask_bridge error)."""
    c = float(base)
    try:
        pro = Path(routed).with_suffix(".kicad_pro")
        if pro.exists():
            for cl in json.loads(pro.read_text()).get("net_settings", {}).get("classes", []):
                c = max(c, float(cl.get("clearance") or 0))
    except (OSError, ValueError):
        pass
    m = re.search(r"\(pad_to_mask_clearance ([\d.]+)\)", Path(inp).read_text(errors="replace"))
    if m:
        c = max(c, float(m.group(1)))
    return c


def run(routed, inp, out, arm, autopsy_json=None, budget=500.0, site_score="plain", log=print, via_spots="plain"):
    t0 = time.time()
    global LEARNED, CHOOSER
    if via_spots == "learned":
        from router.learn.viaspot.chooser import chooser
        CHOOSER = chooser
    else:
        CHOOSER = None
    LEARNED = None
    if site_score == "learned":
        import os
        import pickle
        cache = os.environ.get("PCB_VIA_CACHE")     # pickle from scripts/e084_cache.py (network run on the input board)
        if not cache or not os.path.exists(cache):
            raise SystemExit("site-score learned needs PCB_VIA_CACHE=<scripts/e084_cache.py pickle>")
        LEARNED = pickle.load(open(cache, "rb"))
    b = A.parse_board(Path(routed))
    rules = A.board_rules(inp, None, routed=b)
    if autopsy_json:
        res = json.load(open(autopsy_json))
    else:
        res = A.autopsy(routed, inp, crossings_budget=0.1)
    rules = dict(rules)
    rules["clearance"] = effective_clearance(routed, inp, rules["clearance"])
    nl = len(b["layers"])
    idx = {n: i for i, n in enumerate(b["nets"])}
    pads_of = {}
    for p in b["pads"]:
        if p[7]:
            pads_of.setdefault(p[7], []).append(p)
    todo = [d for d in res["list"] if d["class"] in (("via", "free") if arm == "path" else ("via",))]
    before = {"via_opens": len(todo), "opens": res["opens"]}
    conns = []
    for d in todo:
        k = idx[d["net"]]
        pa, pb = A._pad_at(pads_of.get(k, ()), *d["a"]), A._pad_at(pads_of.get(k, ()), *d["b"])
        if pa is None or pb is None:
            continue
        conns.append(Conn(d, k, pa, pb, pad_layers(pa, nl), pad_layers(pb, nl)))
    added_tracks, added_vias = [], []
    stats = {"closed": 0, "tried": len(conns)}
    by_w = {}
    for c in conns:
        by_w.setdefault(round(c.d["width"], 3), []).append(c)
    for w, cs in sorted(by_w.items()):
        F = Field(b, rules, w)
        sp = F.vsp
        deadline = t0 + budget
        if arm == "path":
            _path(F, cs, sp, b, added_tracks, added_vias, deadline, log)
        elif arm == "grouped":
            _grouped(F, cs, sp, b, added_tracks, added_vias, deadline, log)
        else:
            _alone(F, cs, sp, b, added_tracks, added_vias, deadline, log)
    stats["closed"] = sum(1 for c in conns if c.pieces)
    stats["vias_added"] = len(added_vias)
    stats["how"] = {}
    for c in conns:
        key = "%s:%s" % (c.d["class"], c.how or ("failed: " + (c.reason or "?")))
        stats["how"][key] = stats["how"].get(key, 0) + 1
    stats["how"] = {}
    for c in conns:
        key = "%s:%s" % (c.d["class"], c.how or ("failed: " + (c.reason or "?")))
        stats["how"][key] = stats["how"].get(key, 0) + 1
    stats["seconds"] = round(time.time() - t0, 1)
    _write(routed, out, b, added_tracks, added_vias)
    stats.update(before)
    return stats


def _commit(F, c, b, added_tracks, added_vias):
    k = c.k
    for (x, y) in c.vias:
        F.stamp_via(k, x, y)
        added_vias.append((x, y, k))
        b["vias"].append([x, y, F.rules["via"], F.rules.get("drill", 0.3), k, (1 << F.nl) - 1])
    for (L, pts) in c.pieces:
        for i in range(len(pts) - 1):
            F.stamp_track(k, L, *pts[i], *pts[i + 1])
            added_tracks.append((pts[i], pts[i + 1], L, k, F.w))
            b["tracks"].append([pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], F.w, L, k])


def _try_plan(F, c, plan, sites_pts, margin=9.0):
    """Route the pieces of `plan` through `sites_pts`; returns pieces or None. Stamps nothing."""
    pts = [c.a] + list(sites_pts) + [c.b]
    pieces = []
    for L, p, q in zip(plan, pts[:-1], pts[1:]):
        r = F.route(c.k, L, p, q, margin)
        if r is None:
            return None
        pieces.append((L, r))
    return pieces


def _band(c):
    return max(2.5, min(8.0, c.len * 0.25))


def _path(F, cs, sp, b, added_tracks, added_vias, deadline, log):
    """E085: per open, a one-layer path first (any layer both pads share), else one via with two halves (spots alone)."""
    cs.sort(key=lambda c: c.len)
    for c in cs:
        if time.time() > deadline:
            c.reason = "budget"
            continue
        common = [L for L in c.la if L in c.lb]
        for L in common:
            r = F.route(c.k, L, c.a, c.b, margin=max(9.0, _band(c)))
            if r:
                c.pieces, c.vias, c.how = [(L, r)], [], "one-layer"
                break
        if not c.pieces:
            _solve(F, c, sp, [], deadline)
            if c.pieces:
                c.how = "via"
            else:
                c.reason = ("no one-layer path, " if common else "no shared layer, ") + "no via route"
        if c.pieces:
            _commit(F, c, b, added_tracks, added_vias)


def _path(F, cs, sp, b, added_tracks, added_vias, deadline, log):
    """E085: per open, a one-layer path first (any layer both pads share), else one via with two halves (spots alone)."""
    cs.sort(key=lambda c: c.len)
    for c in cs:
        if time.time() > deadline:
            c.reason = "budget"
            continue
        common = [L for L in c.la if L in c.lb]
        for L in common:
            r = F.route(c.k, L, c.a, c.b, margin=max(9.0, _band(c)))
            if r:
                c.pieces, c.vias, c.how = [(L, r)], [], "one-layer"
                break
        if not c.pieces:
            _solve(F, c, sp, [], deadline)
            if c.pieces:
                c.how = "via"
            else:
                c.reason = ("no one-layer path, " if common else "no shared layer, ") + "no via route"
        if c.pieces:
            _commit(F, c, b, added_tracks, added_vias)


def _alone(F, cs, sp, b, added_tracks, added_vias, deadline, log):
    cs.sort(key=lambda c: c.len)
    for c in cs:
        if time.time() > deadline:
            c.reason = "budget"
            continue
        _solve(F, c, sp, [], deadline)
        if c.pieces:
            _commit(F, c, b, added_tracks, added_vias)


def _solve(F, c, sp, reserved, deadline, chosen=None):
    """Find the best working site(s) for c given `reserved` (sites of others: spacing only). Sets c.pieces / c.vias."""
    global CUR
    CUR = c
    band = _band(c)
    for plan in plan_options(c, F.nl):
        if len(plan) == 2:
            cand = candidates(F, c.k, c.a, c.b, band, 40)
            order = chosen + cand if chosen else cand
            tries = 0
            for sc, x, y in order:
                if conflicts(reserved, x, y, c.k, sp):
                    continue
                if time.time() > deadline or tries >= TRIES:
                    break
                tries += 1
                pcs = _try_plan(F, c, plan, [(x, y)])
                if pcs:
                    c.pieces, c.vias = pcs, [(x, y)]
                    return
        else:
            r = max(3.0, min(8.0, c.len * 0.3))
            c1 = candidates(F, c.k, c.a, c.b, band, 12, near=(c.a, r))
            c2 = candidates(F, c.k, c.a, c.b, band, 12, near=(c.b, r))
            combos = sorted(((s1[0] + s2[0], s1, s2) for s1 in c1 for s2 in c2
                             if math.hypot(s1[1] - s2[1], s1[2] - s2[2]) >= sp), key=lambda t: t[0])
            if chosen:
                combos = [(0, chosen[0], chosen[1])] + combos
            tries = 0
            for _, s1, s2 in combos:
                if conflicts(reserved, s1[1], s1[2], c.k, sp) or conflicts(reserved, s2[1], s2[2], c.k, sp):
                    continue
                if time.time() > deadline or tries >= TRIES:
                    break
                tries += 1
                pcs = _try_plan(F, c, plan, [(s1[1], s1[2]), (s2[1], s2[2])])
                if pcs:
                    c.pieces, c.vias = pcs, [(s1[1], s1[2]), (s2[1], s2[2])]
                    return
    c.reason = "no route"


def _grouped(F, cs, sp, b, added_tracks, added_vias, deadline, log):
    # 1. joint choice: most constrained (fewest candidates) first, rows rewarded, spacing enforced
    band_c = {}
    for c in cs:
        band = _band(c)
        if len(plan_options(c, F.nl)[0]) == 2:
            band_c[id(c)] = [candidates(F, c.k, c.a, c.b, band, 40)]
        else:
            r = max(3.0, min(8.0, c.len * 0.3))
            band_c[id(c)] = [candidates(F, c.k, c.a, c.b, band, 12, near=(c.a, r)),
                             candidates(F, c.k, c.a, c.b, band, 12, near=(c.b, r))]
    cs.sort(key=lambda c: (min(len(x) for x in band_c[id(c)]), c.len))
    sites = []     # (x, y, net)
    pick = {}
    for c in cs:
        lists = band_c[id(c)]
        chosen = []
        for lst in lists:
            best = None
            for sc, x, y in lst:
                if conflicts(sites, x, y, c.k, sp) or any(math.hypot(x - sx, y - sy) < sp for sx, sy in chosen):
                    continue
                v = sc - row_bonus(sites, x, y, c.k, sp)
                if best is None or v < best[0]:
                    best = (v, x, y)
            if best:
                chosen.append((best[1], best[2]))
        if len(chosen) == len(lists):
            pick[id(c)] = [(0.0, x, y) for x, y in chosen]
            sites += [(x, y, c.k) for x, y in chosen]
    # 2. reserve: stamp every chosen via, so no later half runs through another's via spot
    stamped = {}
    for c in cs:
        for (_, x, y) in pick.get(id(c), []):
            F.stamp_via(c.k, x, y)
        stamped[id(c)] = True
    # 3. route in turn, longest first; a connection keeps its reserved spots if they work, else tries its own candidates
    cs.sort(key=lambda c: -c.len)
    for c in cs:
        if time.time() > deadline:
            c.reason = "budget"
            continue
        _solve(F, c, sp, [s for s in sites if s[2] != c.k], deadline, chosen=pick.get(id(c)))
        if c.pieces:
            _commit(F, c, b, [], [])    # vias already stamped; _commit re-stamps (same net, harmless) and records
            for (x, y) in c.vias:
                added_vias.append((x, y, c.k))
            for (L, pts) in c.pieces:
                for i in range(len(pts) - 1):
                    added_tracks.append((pts[i], pts[i + 1], L, c.k, F.w))


# ---------------------------------------------------------------- writing
def _write(routed, out, b, tracks, vias):
    text = Path(routed).read_text()
    names = {int(m.group(1)): m.group(2) for m in re.finditer(r'^\s*\(net (\d+) "((?:[^"\\]|\\.)*)"\)', text, re.M)}
    nid = {v: k for k, v in names.items()}
    nid.update({v.replace('\\"', '"'): k for k, v in names.items()})   # names with escaped quotes
    lay = b["layers"]
    rules_via = None
    drill = None
    m = re.search(r"\(via\s+\(at [^)]*\)\s+\(size ([\d.]+)\)\s+\(drill ([\d.]+)\)", text)
    if m:
        rules_via, drill = float(m.group(1)), float(m.group(2))
    lines = []
    for (p, q, L, k, w) in tracks:
        lines.append('\t(segment\n\t\t(start %.4f %.4f)\n\t\t(end %.4f %.4f)\n\t\t(width %.4f)\n\t\t(layer "%s")\n'
                     '\t\t(net %d)\n\t\t(uuid "%s")\n\t)\n' % (p[0], p[1], q[0], q[1], w, lay[L], nid[b["nets"][k]], uuid.uuid4()))
    for (x, y, k) in vias:
        size = rules_via or 0.6
        lines.append('\t(via\n\t\t(at %.4f %.4f)\n\t\t(size %.4f)\n\t\t(drill %.4f)\n\t\t(layers "%s" "%s")\n\t\t(net %d)\n'
                     '\t\t(uuid "%s")\n\t)\n' % (x, y, size, drill or size / 2, lay[0], lay[-1], nid[b["nets"][k]], uuid.uuid4()))
    i = text.rstrip().rfind(")")
    Path(out).write_text(text[:i] + "".join(lines) + text[i:])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("routed")
    ap.add_argument("input")
    ap.add_argument("out")
    ap.add_argument("--arm", choices=["grouped", "alone"], default="grouped")
    ap.add_argument("--autopsy-json")
    ap.add_argument("--site-score", choices=["plain", "learned"], default="plain")
    ap.add_argument("--via-spots", choices=["plain", "learned"], default="plain")
    ap.add_argument("--budget", type=float, default=500.0)
    ap.add_argument("--summary")
    a = ap.parse_args(argv)
    s = run(a.routed, a.input, a.out, a.arm, a.autopsy_json, a.budget, a.site_score, via_spots=a.via_spots)
    if a.summary:
        Path(a.summary).write_text(json.dumps(s))
    print(json.dumps(s))


if __name__ == "__main__":
    main()
