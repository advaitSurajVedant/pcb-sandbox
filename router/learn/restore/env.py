"""E120: remove-and-restore environment on designer-routed boards (opt-in; nothing else imports it).

A designer board (runs/fixtures/<bid>/raw.kicad_pcb, KiCad 4/5 text) loses the copper of k nets that have no zone and
run beside or across other nets. The E085 finisher machinery (router/finish/grouped_vias: Field grid + A*) puts the
connections back one by one. For every open connection it offers up to MAXC legal candidate paths (one-layer path per
shared layer, else one via at different spots / layer plans, else two vias); legal = routed on the finisher's grid, which
keeps the board's clearance, so every candidate is legal by construction.
Plain pick = the shortest candidate (polyline length + VIA_MM per via). Label of a candidate = partial score
(tools/autopsy.py: (done + live) / connections) after taking it and plain picks for the rest.
"""
import math
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
import autopsy as A  # noqa: E402
from router.finish import grouped_vias as G  # noqa: E402

FIX = ROOT / "runs/fixtures"
META = Path.home() / "pcb-data/pcbench"
MAXC = 8
VIA_MM = 3.0
SEG_RE = re.compile(r"^\s*\(segment .*\(net (\d+)\)\)\s*$")
VIA_RE = re.compile(r"^\s*\(via .*\(net (\d+)\)\)\s*$")


def paths(bid):
    return FIX / bid / "raw.kicad_pcb", META / bid / "unrouted.kicad_pcb"


def strip_nets(raw_text, net_ids):
    """Raw text without the single-line segments and vias of net_ids. Returns (text, removed_lines)."""
    out, n = [], 0
    for ln in raw_text.splitlines(keepends=True):
        m = SEG_RE.match(ln) or VIA_RE.match(ln)
        if m and int(m.group(1)) in net_ids:
            n += 1
            continue
        out.append(ln)
    return "".join(out), n


def net_ids_by_name(text):
    return {m.group(2): int(m.group(1)) for m in re.finditer(r'^\s*\(net (\d+) "?([^")]*)"?\)', text, re.M)}


def pick_nets(b, ratio=0.08, seed=0):
    """Nets without zone, 2..6 pads, whose copper runs beside / across other nets; greedy until ~ratio of connections."""
    import random
    rnd = random.Random(seed)
    zone_nets = {z[1] for z in b["zones"] if z[1]}
    npads = {}
    for p in b["pads"]:
        if p[7]:
            npads[p[7]] = npads.get(p[7], 0) + 1
    segs = {}
    for t in b["tracks"]:
        if t[6]:
            segs.setdefault(t[6], []).append(t)
    total = sum(max(0, v - 1) for v in npads.values())
    allt = [t for t in b["tracks"] if t[6]]
    score = {}
    for k, ts in segs.items():
        if k in zone_nets or not (2 <= npads.get(k, 0) <= 6):
            continue
        s = 0
        for t in ts[:60]:
            x0, x1 = min(t[0], t[2]) - 0.7, max(t[0], t[2]) + 0.7
            y0, y1 = min(t[1], t[3]) - 0.7, max(t[1], t[3]) + 0.7
            for u in allt:
                if u[6] != k and u[5] == t[5] and not (max(u[0], u[2]) < x0 or min(u[0], u[2]) > x1
                                                       or max(u[1], u[3]) < y0 or min(u[1], u[3]) > y1):
                    s += 1
        if s:
            score[k] = s
    ranked = sorted(score, key=lambda k: -score[k] * (0.7 + 0.6 * rnd.random()))
    want = max(4, int(total * ratio))
    chosen, conns = [], 0
    for k in ranked:
        c = npads[k] - 1
        if conns + c > want * 1.3 and conns >= max(4, want * 0.7):
            continue
        chosen.append(k)
        conns += c
        if conns >= want:
            break
    return chosen, conns, total


def pick_window(b, side=20.0, max_conns=60):
    """E122: the densest square (side mm, stride 2.5 mm) of copper (track length + 2 mm per via); returns the nets with copper
    whose midpoint is inside it and no zone, 2..8 pads. Shrinks the side (20, 15, 25 mm) until at most max_conns connections."""
    import numpy as np
    zone_nets = {z[1] for z in b["zones"] if z[1]}
    npads = {}
    for p in b["pads"]:
        if p[7]:
            npads[p[7]] = npads.get(p[7], 0) + 1
    pts = [((t[0] + t[2]) / 2, (t[1] + t[3]) / 2, math.hypot(t[2] - t[0], t[3] - t[1]), t[6]) for t in b["tracks"] if t[6]]
    pts += [(v[0], v[1], 2.0, v[4]) for v in b["vias"] if v[4]]
    if not pts:
        return [], (0, 0, 0, 0), 0
    P = np.array([(x, y, w) for x, y, w, _ in pts])
    K = [k for *_, k in pts]
    out = ([], (0, 0, 0, 0), 0)
    for sd in (side, 15.0, 25.0):
        best, bw = -1, None
        for x in np.arange(P[:, 0].min(), P[:, 0].max() + 0.1, 2.5):
            for y in np.arange(P[:, 1].min(), P[:, 1].max() + 0.1, 2.5):
                m = np.logical_and(np.logical_and(P[:, 0] >= x, P[:, 0] < x + sd), np.logical_and(P[:, 1] >= y, P[:, 1] < y + sd))
                v = P[m, 2].sum()
                if v > best:
                    best, bw = v, (x, y, x + sd, y + sd)
        ins = {K[i] for i in range(len(K)) if bw[0] <= P[i, 0] < bw[2] and bw[1] <= P[i, 1] < bw[3]}
        nets = [k for k in ins if k not in zone_nets and 2 <= npads.get(k, 0) <= 8]
        conns = sum(npads[k] - 1 for k in nets)
        out = (nets, bw, conns)
        if conns <= max_conns:
            break
    return out


def route_weighted(F, k, L, p, q, margin=9.0, halo=3.0, max_exp=250000, attract=None):
    """Like Field.route but cells next to blocked cells cost 1+halo: paths that keep away from other copper (a cost weight)."""
    import heapq
    import numpy as np
    g = F.g
    (ay, ax), (by, bx) = g.cell(*p), g.cell(*q)
    m = int(margin / g.g)
    gy0, gy1 = max(0, min(ay, by) - m), min(g.H - 1, max(ay, by) + m)
    gx0, gx1 = max(0, min(ax, bx) - m), min(g.W - 1, max(ax, bx) + m)
    sub = g.full[L][gy0:gy1 + 1, gx0:gx1 + 1]
    free = ((sub == 0) | (sub == k))
    h, w = free.shape
    sy, sx, ty, tx = ay - gy0, ax - gx0, by - gy0, bx - gx0
    for (cy, cx) in ((sy, sx), (ty, tx)):
        free[max(0, cy - 1):cy + 2, max(0, cx - 1):cx + 2] |= (sub[max(0, cy - 1):cy + 2, max(0, cx - 1):cx + 2] != -1)
        free[cy, cx] = True
    blocked = ~free
    near = np.zeros_like(blocked)
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2):
            near |= np.roll(np.roll(blocked, dy, 0), dx, 1)
    wtm = 1.0 + halo * near
    if attract is not None:   # E122 bundle: free cells beside copper of net `attract` cost half
        ar = (sub == attract)
        nb = np.zeros_like(ar)
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                nb |= np.roll(np.roll(ar, dy, 0), dx, 1)
        wtm = np.where(np.logical_and(nb, free), np.minimum(wtm, 1.0) * 0.5, wtm)
    wt = wtm.ravel().tolist()
    fl = free.ravel().tolist()
    start, goal = sy * w + sx, ty * w + tx
    S2 = G.S2
    gs, par, heap, done = {start: 0.0}, {}, [(0.0, start)], set()
    steps = ((-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0), (-1, -1, S2), (-1, 1, S2), (1, -1, S2), (1, 1, S2))
    exp = 0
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
        for dy, dx, cost in steps:
            ny, nx = cy + dy, cx + dx
            if ny < 0 or nx < 0 or ny >= h or nx >= w:
                continue
            n = ny * w + nx
            if not fl[n] or n in done:
                continue
            if dy and dx and not (fl[cy * w + nx] and fl[ny * w + cx]):
                continue
            ng = gs[c] + cost * wt[n]
            if ng < gs.get(n, 1e18):
                gs[n], par[n] = ng, c
                ddx, ddy = abs(nx - tx), abs(ny - ty)
                heapq.heappush(heap, (ng + (ddx + ddy) + (S2 - 2) * min(ddx, ddy), n))
    else:
        return None
    cells = [goal]
    while cells[-1] != start:
        cells.append(par[cells[-1]])
    cells.reverse()
    pts = [F.xy(c // w + gy0, c % w + gx0) for c in cells]
    pts = [tuple(p)] + pts[1:-1] + [tuple(q)] if len(pts) > 2 else [tuple(p), tuple(q)]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, bb, c = out[-1], pts[i], pts[i + 1]
        if abs((bb[0] - a[0]) * (c[1] - bb[1]) - (bb[1] - a[1]) * (c[0] - bb[0])) > 1e-6:
            out.append(bb)
    out.append(pts[-1])
    return out


class Episode:
    """One board with nets removed. Holds the finisher grid; snapshot / restore make rollouts cheap."""

    def __init__(self, bid, tmp, ratio=0.08, seed=0, window=None):
        self.bid, self.tmp = bid, Path(tmp)
        self.raw, self.unr = paths(bid)
        text = self.raw.read_text(errors="replace")
        b0 = A.parse_board(self.raw)
        self.window = None
        if window:
            from collections import Counter
            self.removed, self.window, self.nconn_removed = pick_window(b0, window)
            self.total = sum(max(0, v - 1) for v in Counter(p[7] for p in b0["pads"] if p[7]).values())
        else:
            self.removed, self.nconn_removed, self.total = pick_nets(b0, ratio, seed)
        names = [b0["nets"][k] for k in self.removed]
        nid = self.nid = net_ids_by_name(text)
        ids = {nid[n] for n in names if n in nid}
        self.design_b = b0
        self.stripped, nrem = strip_nets(text, ids)
        self.nrem_lines = nrem
        self.base = self.tmp / "base.kicad_pcb"
        self.base.write_text(self.stripped)
        # the unrouted pcbench board names the connections; the autopsy counts them against it
        self.input = self.unr if self.unr.exists() else self.raw
        self.b = A.parse_board(self.base)
        rules = dict(A.board_rules(self.input, None, routed=self.b))
        rules["clearance"] = G.effective_clearance(self.base, self.input, rules["clearance"])
        self.rules = rules
        self.nl = len(self.b["layers"])
        res = A.autopsy(self.base, self.input, crossings_budget=0)
        self.before = res.get("live") or {}
        idx = {n: i for i, n in enumerate(self.b["nets"])}
        pads_of = {}
        for p in self.b["pads"]:
            if p[7]:
                pads_of.setdefault(p[7], []).append(p)
        self.conns = []
        for d in res["list"]:
            if d["net"] not in names or d["class"] not in ("free", "via"):
                continue
            k = idx[d["net"]]
            pa, pb = A._pad_at(pads_of.get(k, ()), *d["a"]), A._pad_at(pads_of.get(k, ()), *d["b"])
            if pa is None or pb is None:
                continue
            self.conns.append(G.Conn(d, k, pa, pb, G.pad_layers(pa, self.nl), G.pad_layers(pb, self.nl)))
        ws = {}
        for c in self.conns:
            ws[round(c.d["width"], 3)] = ws.get(round(c.d["width"], 3), 0) + 1
        self.w = max(ws, key=ws.get) if ws else 0.25
        self.conns = [c for c in self.conns if round(c.d["width"], 3) == self.w]
        self.conns.sort(key=lambda c: c.len)
        self.F = G.Field(self.b, rules, self.w)
        self.sp = self.F.vsp
        self.tracks, self.vias = [], []
        self.nt0, self.nv0 = len(self.b["tracks"]), len(self.b["vias"])

    # ------------------------------------------------------------------ state
    def snapshot(self):
        g = self.F.g
        return ([a.copy() for a in g.full], g.vfull.copy(), len(self.tracks), len(self.vias))

    def restore(self, s):
        g = self.F.g
        for a, b in zip(g.full, s[0]):
            a[...] = b
        g.vfull[...] = s[1]
        del self.tracks[s[2]:], self.vias[s[3]:]
        del self.b["tracks"][self.nt0 + s[2]:], self.b["vias"][self.nv0 + s[3]:]

    def commit(self, c, cand):
        c.pieces, c.vias = cand["pieces"], cand["vias"]
        G._commit(self.F, c, self.b, self.tracks, self.vias)

    # ------------------------------------------------------------------ candidates
    def candidates(self, c, maxn=MAXC):
        F, out, seen = self.F, [], set()

        def add(pieces, vias, how):
            ln = sum(math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]) for _, p in pieces for i in range(len(p) - 1))
            key = (tuple(L for L, _ in pieces), tuple((round(x, 1), round(y, 1)) for x, y in vias))
            if key in seen:
                return
            seen.add(key)
            out.append({"pieces": pieces, "vias": list(vias), "how": how, "len": ln, "cost": ln + VIA_MM * len(vias),
                        "layers": [L for L, _ in pieces]})

        common = [L for L in c.la if L in c.lb]
        for L in common:
            r = F.route(c.k, L, c.a, c.b, margin=max(9.0, G._band(c)))
            if r:
                add([(L, r)], [], "one-layer")
                r2 = route_weighted(F, c.k, L, c.a, c.b, margin=max(9.0, G._band(c)))
                if r2:
                    add([(L, r2)], [], "one-layer-halo")
        band = G._band(c)
        for plan in G.plan_options(c, F.nl):
            if len(out) >= maxn:
                break
            got = 0
            if len(plan) == 2:
                tries = 0
                for sc, x, y in G.candidates(F, c.k, c.a, c.b, band, 40):
                    if tries >= G.TRIES or got >= 3 or len(out) >= maxn:
                        break
                    tries += 1
                    pcs = G._try_plan(F, c, plan, [(x, y)])
                    if pcs:
                        add(pcs, [(x, y)], "via")
                        got += 1
            else:
                r = max(3.0, min(8.0, c.len * 0.3))
                c1 = G.candidates(F, c.k, c.a, c.b, band, 8, near=(c.a, r))
                c2 = G.candidates(F, c.k, c.a, c.b, band, 8, near=(c.b, r))
                combos = sorted(((s1[0] + s2[0], s1, s2) for s1 in c1 for s2 in c2
                                 if math.hypot(s1[1] - s2[1], s1[2] - s2[2]) >= self.sp), key=lambda t: t[0])
                tries = 0
                for _, s1, s2 in combos:
                    if tries >= 8 or got >= 2 or len(out) >= maxn:
                        break
                    tries += 1
                    pcs = G._try_plan(F, c, plan, [(s1[1], s1[2]), (s2[1], s2[2])])
                    if pcs:
                        add(pcs, [(s1[1], s1[2]), (s2[1], s2[2])], "via2")
                        got += 1
        out.sort(key=lambda d: d["cost"])
        return out[:maxn]

    # ------------------------------------------------------------------ score
    def score(self, tag="x"):
        out = self.tmp / ("s_%s.kicad_pcb" % tag)
        lay = self.b["layers"]
        nid = self.nid
        size = self.rules["via"]
        lines = ["  (segment (start %.4f %.4f) (end %.4f %.4f) (width %.4f) (layer %s) (net %d))\n"
                 % (p[0], p[1], q[0], q[1], w, lay[L], nid[self.b["nets"][k]]) for (p, q, L, k, w) in self.tracks]
        lines += ["  (via (at %.4f %.4f) (size %.4f) (drill %.4f) (layers %s %s) (net %d))\n"
                  % (x, y, size, self.rules.get("drill", size / 2), lay[0], lay[-1], nid[self.b["nets"][k]])
                  for (x, y, k) in self.vias]
        i = self.stripped.rstrip().rfind(")")
        out.write_text(self.stripped[:i] + "".join(lines) + self.stripped[i:])
        r = A.autopsy(out, self.input, crossings_budget=0)
        lv = r.get("live") or {}
        return lv.get("score", 0.0), r["opens"]

    def plain_rest(self, start, deadline=None):
        """Plain picks (shortest candidate) for conns[start:], committing each. Returns number put back."""
        n = 0
        for c in self.conns[start:]:
            if deadline and time.time() > deadline:
                break
            cs = self.candidates(c)
            if cs:
                self.commit(c, cs[0])
                n += 1
        return n
