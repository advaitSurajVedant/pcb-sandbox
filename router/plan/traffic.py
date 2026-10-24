"""Whole-board traffic planner (E074, opt-in, used by no candidate yet).

plan(model, budget_s) -> dict. Coarse grid (tile = 4 track pitches), two copper layers, vias = layer steps inside a
tile. Edge capacity = tracks that fit across the tile edge between obstacles. Connections between the same two parts
form a bundle (split in chunks of <= CHUNK wires); negotiated congestion: route all chunks, raise history on overfull
edges, rip up the whole bundles that cross them, reroute, until none is overfull or the time is up.
Pure python + numpy (the model comes from router.plan.extract).
"""
import heapq
import math
import time

import numpy as np

CHUNK = 4
VIA_COST = 3.0


def build_grid(m):
    w, c = m["w"], m["clr"]
    pitch = w + c
    T = 4 * pitch
    x0, y0, x1, y1 = m["bbox"]
    W, H = max(1, int(math.ceil((x1 - x0) / T))), max(1, int(math.ceil((y1 - y0) / T)))
    s = pitch / 3.0  # raster cell
    NX, NY = int(math.ceil(W * T / s)), int(math.ceil(H * T / s))
    blk = np.zeros((2, NY, NX), bool)
    inf = c + w / 2

    def paint(rect, layers, grow):
        a, b2, c2, d2 = rect
        i0, i1 = max(0, int((a - grow - x0) / s)), min(NX, int(math.ceil((c2 + grow - x0) / s)))
        j0, j1 = max(0, int((b2 - grow - y0) / s)), min(NY, int(math.ceil((d2 + grow - y0) / s)))
        for l in layers:
            blk[l, j0:j1, i0:i1] = True

    for p in m["pads"]:
        paint(p["rect"], p["layers"], inf)
    for a in m["areas"]:
        paint(a["rect"], a["layers"], w / 2)
    # board edge margin: centre-line keep-out of 0.3 mm + w/2 inside the bbox border
    em = 0.3 + w / 2
    cells = int(math.ceil(em / s))
    blk[:, :cells, :] = True
    blk[:, :, :cells] = True
    ex, ey = int((x1 - x0) / s), int((y1 - y0) / s)
    blk[:, max(0, ey - cells):, :] = True
    blk[:, :, max(0, ex - cells):] = True
    t = int(round(T / s))  # raster cells per tile (T/s = 12)
    N = W * H
    # capacity: E[l][y][x] edge (x,y)-(x+1,y) crosses the vertical line at column (x+1)*t; S likewise
    capE = np.zeros((2, H, W), np.int32)
    capS = np.zeros((2, H, W), np.int32)
    free = ~blk

    def runs_count(col):  # col: bool array of free centre-line cells along the edge -> tracks
        if not col.any():
            return 0
        d = np.diff(np.concatenate(([0], col.astype(np.int8), [0])))
        st, en = np.where(d == 1)[0], np.where(d == -1)[0]
        return int(sum(int(((e - b) * s) / pitch) + 1 for b, e in zip(st, en)))

    for l in range(2):
        for y in range(H):
            for x in range(W - 1):
                cx = (x + 1) * t
                if cx < NX:
                    capE[l, y, x] = runs_count(free[l, y * t:(y + 1) * t, cx])
        for y in range(H - 1):
            cy = (y + 1) * t
            for x in range(W):
                if cy < NY:
                    capS[l, y, x] = runs_count(free[l, cy, x * t:(x + 1) * t])
    # via capacity per tile: free area / via footprint
    vp = max(m["via_d"] + c, pitch)
    capV = np.zeros((H, W), np.int32)
    fa = (free[0] & free[1]).astype(np.int32)
    for y in range(H):
        for x in range(W):
            a = fa[y * t:(y + 1) * t, x * t:(x + 1) * t].sum() * s * s
            capV[y, x] = int(a / (vp * vp))
    return dict(W=W, H=H, T=T, x0=x0, y0=y0, capE=capE, capS=capS, capV=capV, pitch=pitch, blk=blk, s=s, t=t)


def tile_of(g, x, y):
    return (min(g["W"] - 1, max(0, int((x - g["x0"]) / g["T"]))), min(g["H"] - 1, max(0, int((y - g["y0"]) / g["T"]))))


def make_chunks(m, g):
    """Bundles by part pair; chunks of <= CHUNK wires. Returns (chunks, conn_chunk index list)."""
    by = {}
    for i, c in enumerate(m["conns"]):
        key = tuple(sorted((c["a"]["ref"], c["b"]["ref"])))
        by.setdefault(key, []).append(i)
    chunks, cc = [], [None] * len(m["conns"])
    for key, ids in by.items():
        if key[0] == key[1]:
            for i in ids:
                cc[i] = None  # local to one part: no corridor needed
            continue
        # order along the A->B direction so neighbours share a chunk
        ids.sort(key=lambda i: (m["conns"][i]["a"]["x"] + 1e-3 * m["conns"][i]["a"]["y"]))
        bid = len(set(ch["bundle"] for ch in chunks))
        for k in range(0, len(ids), CHUNK):
            sub = ids[k:k + CHUNK]
            pa = [m["conns"][i]["a"] for i in sub]
            pb = [m["conns"][i]["b"] for i in sub]
            ref = key[0]
            # orient: "a" end = pads whose ref is key[0]
            ea, eb = [], []
            for i in sub:
                c = m["conns"][i]
                if c["a"]["ref"] == ref:
                    ea.append(c["a"]), eb.append(c["b"])
                else:
                    ea.append(c["b"]), eb.append(c["a"])
            mx = lambda L, k_: sum(p[k_] for p in L) / len(L)  # noqa: E731
            ch = dict(bundle=bid, ids=sub, k=len(sub), src=tile_of(g, mx(ea, "x"), mx(ea, "y")),
                      dst=tile_of(g, mx(eb, "x"), mx(eb, "y")),
                      sl=sorted(set(l for p in ea for l in p["layers"])), dl=sorted(set(l for p in eb for l in p["layers"])))
            for i in sub:
                cc[i] = len(chunks)
            chunks.append(ch)
    return chunks, cc


def pin_access(m, g):
    """A pin must be able to leave its own tile (its own pad does not block it): every edge of a tile that holds
    pins gets at least ceil(pins/2) tracks on the layers those pins sit on; vias at least the pin count."""
    cnt = {}
    for c in m["conns"]:
        for e in (c["a"], c["b"]):
            t = tile_of(g, e["x"], e["y"])
            for l in e["layers"]:
                cnt[(l, t)] = cnt.get((l, t), 0) + 1
    for (l, (x, y)), n in cnt.items():
        k = max(1, n)
        if x < g["W"] - 1:
            g["capE"][l, y, x] = max(g["capE"][l, y, x], k)
        if x > 0:
            g["capE"][l, y, x - 1] = max(g["capE"][l, y, x - 1], k)
        if y < g["H"] - 1:
            g["capS"][l, y, x] = max(g["capS"][l, y, x], k)
        if y > 0:
            g["capS"][l, y - 1, x] = max(g["capS"][l, y - 1, x], k)
        g["capV"][y, x] = max(g["capV"][y, x], n)


class Plan:
    def __init__(self, g):
        self.g = g
        W, H = g["W"], g["H"]
        self.W, self.H, self.N = W, H, W * H
        L = 2 * self.N
        self.capE = g["capE"].reshape(-1).tolist()
        self.capS = g["capS"].reshape(-1).tolist()
        self.capV = g["capV"].reshape(-1).tolist()
        self.useE, self.useS = [0] * L, [0] * L
        self.useV = [0] * self.N
        self.hE, self.hS, self.hV = [0.0] * L, [0.0] * L, [0.0] * self.N
        self.pf = 0.6

    def edge_cost(self, arr, use, hist, cap, e, k):
        over = use[e] + k - cap[e]
        return (1.0 + hist[e]) * (1.0 + (self.pf * over if over > 0 else 0.0))

    def route(self, ch):
        """A* from src tile (layers sl) to dst tile (layers dl). Returns list of ('E'|'S'|'V', idx) edges or None."""
        W, N, H = self.W, self.N, self.H
        k = ch["k"]
        sx, sy = ch["src"]
        dx, dy = ch["dst"]
        goal = {l * N + dy * W + dx for l in ch["dl"]}
        pen = ch.get("pen")  # E076 corridor prior (default off): extra cost of entering a tile, L: 2N (layer-major), V: N
        pL, pV = (pen["L"], pen["V"]) if pen else (None, None)
        pad = 12
        while True:
            xa, xb = max(0, min(sx, dx) - pad), min(W - 1, max(sx, dx) + pad)
            ya, yb = max(0, min(sy, dy) - pad), min(H - 1, max(sy, dy) + pad)
            best = {}
            prev = {}
            pq = []
            for l in ch["sl"]:
                n0 = l * N + sy * W + sx
                best[n0] = 0.0
                heapq.heappush(pq, (abs(sx - dx) + abs(sy - dy), 0.0, n0))
            found = None
            capE, capS, capV = self.capE, self.capS, self.capV
            useE, useS, useV = self.useE, self.useS, self.useV
            hE, hS, hV = self.hE, self.hS, self.hV
            pf = self.pf
            while pq:
                f, gc, n = heapq.heappop(pq)
                if gc > best.get(n, 1e18):
                    continue
                if n in goal:
                    found = n
                    break
                l, r = divmod(n, N)
                y, x = divmod(r, W)
                nb = []
                if x + 1 <= xb:
                    e = n
                    o = useE[e] + k - capE[e]
                    nb.append((n + 1, (1.0 + hE[e]) * (1.0 + (pf * o if o > 0 else 0.0)), ("E", e)))
                if x - 1 >= xa:
                    e = n - 1
                    o = useE[e] + k - capE[e]
                    nb.append((n - 1, (1.0 + hE[e]) * (1.0 + (pf * o if o > 0 else 0.0)), ("E", e)))
                if y + 1 <= yb:
                    e = n
                    o = useS[e] + k - capS[e]
                    nb.append((n + W, (1.0 + hS[e]) * (1.0 + (pf * o if o > 0 else 0.0)), ("S", e)))
                if y - 1 >= ya:
                    e = n - W
                    o = useS[e] + k - capS[e]
                    nb.append((n - W, (1.0 + hS[e]) * (1.0 + (pf * o if o > 0 else 0.0)), ("S", e)))
                o = useV[r] + k - capV[r]
                nb.append((n + N if l == 0 else n - N,
                           VIA_COST * (1.0 + hV[r]) * (1.0 + (pf * o if o > 0 else 0.0)), ("V", r)))
                for n2, c, ed in nb:
                    g2 = gc + c
                    if pL is not None:
                        g2 += pV[r] if ed[0] == "V" else pL[n2]
                    if g2 < best.get(n2, 1e18):
                        best[n2] = g2
                        prev[n2] = (n, ed)
                        r2 = n2 % N
                        y2, x2 = divmod(r2, W)
                        heapq.heappush(pq, (g2 + abs(x2 - dx) + abs(y2 - dy), g2, n2))
            if found is not None:
                path = []
                n = found
                while n in prev:
                    n, ed = prev[n]
                    path.append(ed)
                return path
            if xa == 0 and ya == 0 and xb == W - 1 and yb == H - 1:
                return None
            pad *= 3

    def apply(self, path, k, sign):
        for t, e in path:
            if t == "E":
                self.useE[e] += sign * k
            elif t == "S":
                self.useS[e] += sign * k
            else:
                self.useV[e] += sign * k

    def overfull(self):
        o = set()
        for t, use, cap in (("E", self.useE, self.capE), ("S", self.useS, self.capS), ("V", self.useV, self.capV)):
            for e, u in enumerate(use):
                if u > cap[e]:
                    o.add((t, e))
        return o


def plan(m, budget_s=60.0, max_rounds=1000, capfn=None, prior=None):
    t0 = time.monotonic()
    g = build_grid(m)
    if capfn is not None:  # optional capacity hook (E075): capfn(m, g) edits g['capE'/'capS'] in place; default off
        capfn(m, g)
    chunks, cc = make_chunks(m, g)
    pin_access(m, g)
    if prior is not None:  # E076 hook (default off): prior(m, g, chunks) -> per chunk None or dict(L=, V=) tile costs
        for ch, pn in zip(chunks, prior(m, g, chunks)):
            ch["pen"] = pn
    P = Plan(g)
    order = sorted(range(len(chunks)), key=lambda i: -(abs(chunks[i]["src"][0] - chunks[i]["dst"][0]) +
                                                       abs(chunks[i]["src"][1] - chunks[i]["dst"][1])))
    paths = [None] * len(chunks)
    for i in order:
        paths[i] = P.route(chunks[i])
        if paths[i]:
            P.apply(paths[i], chunks[i]["k"], 1)
    rounds, over = 0, P.overfull()
    hf = 0.4
    while over and rounds < max_rounds and time.monotonic() - t0 < budget_s:
        rounds += 1
        for t, e in over:
            ov = {"E": (P.useE, P.capE, P.hE), "S": (P.useS, P.capS, P.hS), "V": (P.useV, P.capV, P.hV)}[t]
            ov[2][e] += hf * (ov[0][e] - ov[1][e])
        P.pf = min(P.pf * 1.1, 1e4)
        bad = set()
        for i, p in enumerate(paths):
            if p and any(ed in over for ed in p):
                bad.add(chunks[i]["bundle"])
        redo = [i for i, c in enumerate(chunks) if c["bundle"] in bad]
        for i in redo:
            if paths[i]:
                P.apply(paths[i], chunks[i]["k"], -1)
        for i in redo:
            if time.monotonic() - t0 > budget_s:
                paths[i] = None
                continue
            paths[i] = P.route(chunks[i])
            if paths[i]:
                P.apply(paths[i], chunks[i]["k"], 1)
        over = P.overfull()
    return dict(grid=dict(W=g["W"], H=g["H"], T=round(g["T"], 3)), chunks=chunks, conn_chunk=cc, paths=paths,
                overfull=sorted(over), rounds=rounds, seconds=round(time.monotonic() - t0, 1),
                unrouted=sum(1 for p in paths if p is None), grid_obj=g,
                hist=dict(E=P.hE, S=P.hS, V=P.hV))
