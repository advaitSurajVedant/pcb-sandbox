"""Plan-first core, P1 (E209): bundles from the pins, then a plan on a coarse grid before any wire is laid.

plan_board(input_path) -> plan dict:  each bundle's cells, its layer per stretch, its via rows.
Model (approximate, said plainly): a cell edge on a layer has a capacity in lanes (free length of the edge at the wire
pitch); a bundle of n wires uses n lanes of every edge it crosses; a layer change is a row of n vias in one cell and
needs free room on all layers there (via capacity). Negotiated congestion (PathFinder): all bundles are re-routed each
round, hardest first, with a cost that rises on edges and cells used over their room, until none is over.
"""
import heapq
import importlib.util
import json
import math
import sys
import time
import zlib
import struct
from pathlib import Path

import numpy as np

UTIL = 0.75   # usable share of a cell edge; the designers' own wires fit 95%+ of mid-route edges at this (E209 step 2)
ROOT = Path(__file__).resolve().parents[2]


def _autopsy():
    if "autopsy" in sys.modules:
        return sys.modules["autopsy"]
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools" / "autopsy.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules["autopsy"] = m
    sp.loader.exec_module(m)
    return m


def load_designer(A, raw, tmpdir):
    """Parse the designer's board; old KiCad-4 files name the copper layers Front/Back, which parse_board skips."""
    des = A.parse_board(Path(raw))
    if des["tracks"]:
        return des
    import re
    txt = Path(raw).read_text(errors="replace")
    txt = re.sub(r"\bFront\b", "F.Cu", txt)
    txt = re.sub(r"\bBack\b", "B.Cu", txt)
    Path(tmpdir).mkdir(parents=True, exist_ok=True)
    q = Path(tmpdir) / "raw_fixed.kicad_pcb"
    q.write_text(txt)
    return A.parse_board(q)


class Grid:
    def __init__(self, b, rules, cell=2.5, res=0.1, util=None):
        self.util = UTIL if util is None else util
        from shapely.geometry import Polygon
        from shapely import contains_xy
        self.b, self.cell, self.res = b, cell, res
        x0, y0, x1, y1 = b["bbox"]
        self.x0, self.y0 = x0, y0
        self.nx, self.ny = int(math.ceil((x1 - x0) / cell)), int(math.ceil((y1 - y0) / cell))
        self.L = len(b["layers"])
        k = int(round(cell / res))
        self.k = k
        W, H = self.nx * k, self.ny * k
        clr, w = rules["clearance"], rules["default_width"]
        self.w, self.clr = w, clr
        self.pitch = w + clr
        self.vpitch = rules["via"] + clr
        free = np.ones((self.L, H, W), bool)
        # outside the edge (or its keep-out) is not free
        ring = None
        best = 0.0
        for e in b["edges"]:
            if len(e) >= 8:
                pts = list(zip(e[0::2], e[1::2]))
                try:
                    pg = Polygon(pts)
                    if pg.is_valid and pg.area > best:
                        best, ring = pg.area, pg
                except ValueError:
                    pass
        if ring is not None:
            inner = ring.buffer(-rules["edge_clearance"])
            xs = x0 + (np.arange(W) + 0.5) * res
            ys = y0 + (np.arange(H) + 0.5) * res
            X, Y = np.meshgrid(xs, ys)
            ins = contains_xy(inner, X, Y)
            free &= ins[None]
        infl = clr + w / 2
        for p in b["pads"]:
            x, y, pw, ph, pa, shape, mask = p[0], p[1], p[2], p[3], p[4], p[5], p[6]
            if abs(math.sin(math.radians(pa))) > 0.7:
                pw, ph = ph, pw
            ia, ib = int((x - pw / 2 - infl - x0) / res), int((x + pw / 2 + infl - x0) / res) + 1
            ja, jb = int((y - ph / 2 - infl - y0) / res), int((y + ph / 2 + infl - y0) / res) + 1
            ia, ja, ib, jb = max(ia, 0), max(ja, 0), min(ib, W), min(jb, H)
            if ia >= ib or ja >= jb:
                continue
            for li in range(self.L):
                if mask >> li & 1:
                    free[li, ja:jb, ia:ib] = False
        self.free = free
        self.ex, self.ey = self._edge_caps()
        self._via_caps()

    def _edge_caps(self):
        k, res = self.k, self.res
        lanes = self.pitch / res / self.util
        L, H, W = self.free.shape
        # east edge of cell (i,j): pixel column (i+1)*k; free if free on both sides
        ex = np.zeros((L, self.ny, max(self.nx - 1, 0)), int)
        ey = np.zeros((L, max(self.ny - 1, 0), self.nx), int)
        for li in range(L):
            f = self.free[li]
            for i in range(self.nx - 1):
                col = f[:, (i + 1) * k - 1] & f[:, (i + 1) * k]
                ex[li, :, i] = (col.reshape(self.ny, k).sum(1) / lanes).astype(int)
            for j in range(self.ny - 1):
                row = f[(j + 1) * k - 1, :] & f[(j + 1) * k, :]
                ey[li, j, :] = (row.reshape(self.nx, k).sum(1) / lanes).astype(int)
        return ex, ey

    def _via_caps(self):
        k = self.k
        allfree = self.free.all(axis=0)
        area = allfree.reshape(self.ny, k, self.nx, k).sum((1, 3)) * self.res ** 2
        self.vcap = (area * 0.6 / (1.5 * self.vpitch ** 2)).astype(int)
        self.lfree = np.stack([self.free[li].reshape(self.ny, k, self.nx, k).mean((1, 3)) for li in range(self.L)])

    def cell_of(self, x, y):
        return (min(max(int((x - self.x0) / self.cell), 0), self.nx - 1),
                min(max(int((y - self.y0) / self.cell), 0), self.ny - 1))

    def center(self, i, j):
        return (self.x0 + (i + 0.5) * self.cell, self.y0 + (j + 0.5) * self.cell)


def _pad_layers(b, x, y, L):
    best, m = 1e9, (1 << L) - 1
    for p in b["pads"]:
        d = abs(p[0] - x) + abs(p[1] - y)
        if d < best:
            best, m = d, p[6]
    return [li for li in range(L) if m >> li & 1] or list(range(L))


def plan_bundles(g, bundles, rounds=40, via_cost=2.0, seed=0, nbund=None):
    """Negotiated-congestion planning of all bundles together. Returns (paths, stats)."""
    L, nx, ny = g.L, g.nx, g.ny
    cap_x, cap_y = g.ex.copy(), g.ey.copy()
    # cells holding bundle pin ends are exempt (the ribbon fans out of the part there): room for at least all wires
    info = []
    for bi, bd in enumerate(bundles):
        n = bd["wires"]
        ca = [g.cell_of(*p) for p in bd["ends_a"]]
        cb = [g.cell_of(*p) for p in bd["ends_b"]]
        ma = g.cell_of(*[sum(v) / len(v) for v in zip(*bd["ends_a"])])
        mb = g.cell_of(*[sum(v) / len(v) for v in zip(*bd["ends_b"])])
        la = _pad_layers(g.b, *bd["ends_a"][0], L)
        lb = _pad_layers(g.b, *bd["ends_b"][0], L)
        info.append(dict(n=n, a=ma, b=mb, la=la, lb=lb, ex=set(ca + cb + [ma, mb])))
    exempt = {}
    for k, inf in enumerate(info):
        for (i, j) in inf["ex"]:
            for di in range(-1, 2):
                for dj in range(-1, 2):
                    exempt[(i + di, j + dj)] = max(exempt.get((i + di, j + dj), 0), inf["n"])
    for (i, j), n in exempt.items():
        if 0 <= i < nx and 0 <= j < ny:
            if i < nx - 1:
                cap_x[:, j, i] = np.maximum(cap_x[:, j, i], n)
            if i > 0:
                cap_x[:, j, i - 1] = np.maximum(cap_x[:, j, i - 1], n)
            if j < ny - 1:
                cap_y[:, j, i] = np.maximum(cap_y[:, j, i], n)
            if j > 0:
                cap_y[:, j - 1, i] = np.maximum(cap_y[:, j - 1, i], n)
    vcap = g.vcap.copy()
    for (i, j), n in exempt.items():
        if 0 <= i < nx and 0 <= j < ny:
            vcap[j, i] = max(vcap[j, i], n)
    use_x, use_y = np.zeros_like(cap_x), np.zeros_like(cap_y)
    use_v = np.zeros_like(vcap)
    hist_x, hist_y = np.zeros(cap_x.shape), np.zeros(cap_y.shape)
    hist_v = np.zeros(vcap.shape)
    order = sorted(range(len(bundles)), key=lambda k: (-info[k]["n"], -(abs(info[k]["a"][0] - info[k]["b"][0])
                                                                     + abs(info[k]["a"][1] - info[k]["b"][1]))))
    paths = [None] * len(bundles)
    stats = {"rounds": 0, "overuse": None, "unrouted": 0}

    def route(k, pres):
        inf = info[k]
        n = inf["n"]
        dist = {}
        prev = {}
        pq = []
        for li in inf["la"]:
            s = (inf["a"][0], inf["a"][1], li)
            dist[s] = 0.0
            heapq.heappush(pq, (0.0, s))
        goals = {(inf["b"][0], inf["b"][1], li) for li in inf["lb"]}
        found = None
        while pq:
            d, s = heapq.heappop(pq)
            if d > dist.get(s, 1e18):
                continue
            if s in goals:
                found = s
                break
            i, j, li = s
            nbrs = []
            if i < nx - 1:
                nbrs.append(((i + 1, j, li), cap_x[li, j, i], use_x, hist_x, (li, j, i)))
            if i > 0:
                nbrs.append(((i - 1, j, li), cap_x[li, j, i - 1], use_x, hist_x, (li, j, i - 1)))
            if j < ny - 1:
                nbrs.append(((i, j + 1, li), cap_y[li, j, i], use_y, hist_y, (li, j, i)))
            if j > 0:
                nbrs.append(((i, j - 1, li), cap_y[li, j - 1, i], use_y, hist_y, (li, j - 1, i)))
            for t, cp, use, hist, ix in nbrs:
                if cp <= 0:
                    continue
                over = max(0, use[ix] + n - cp)
                c = (1.0 + hist[ix]) * (1.0 + pres * over / n)
                nd = d + c
                if nd < dist.get(t, 1e18):
                    dist[t] = nd
                    prev[t] = s
                    heapq.heappush(pq, (nd, t))
            if vcap[j, i] > 0:
                over = max(0, use_v[j, i] + n - vcap[j, i])
                c = via_cost * (1.0 + hist_v[j, i]) * (1.0 + pres * over / n)
                for lj in range(L):
                    if lj != li and g.lfree[lj, j, i] > 0.0:
                        t = (i, j, lj)
                        nd = d + c
                        if nd < dist.get(t, 1e18):
                            dist[t] = nd
                            prev[t] = s
                            heapq.heappush(pq, (nd, t))
        if found is None:
            return None
        p = [found]
        while p[-1] in prev:
            p.append(prev[p[-1]])
        return p[::-1]

    def apply(p, n, sign):
        for s, t in zip(p, p[1:]):
            (i, j, li), (i2, j2, l2) = s, t
            if l2 != li:
                use_v[j, i] += sign * n
            elif j == j2:
                use_x[li, j, min(i, i2)] += sign * n
            else:
                use_y[li, min(j, j2), i] += sign * n

    for r in range(rounds):
        pres = 0.6 * (1.7 ** r)
        for k in order:
            if paths[k]:
                apply(paths[k], info[k]["n"], -1)
            paths[k] = route(k, pres)
            if paths[k]:
                apply(paths[k], info[k]["n"], +1)
        ox, oy, ov = np.maximum(use_x - cap_x, 0), np.maximum(use_y - cap_y, 0), np.maximum(use_v - vcap, 0)
        tot = int((ox > 0).sum() + (oy > 0).sum() + (ov > 0).sum())
        stats.update(rounds=r + 1, overuse=tot, unrouted=sum(1 for p in paths if p is None))
        if tot == 0:
            break
        hist_x += 0.3 * (ox > 0)
        hist_y += 0.3 * (oy > 0)
        hist_v += 0.3 * (ov > 0)
    # edges still over: where, layer, pin cell or mid-route, and the load split bundle / single
    nb = len(bundles) if nbund is None else nbund
    ub_x, ub_y, ub_v = np.zeros_like(use_x), np.zeros_like(use_y), np.zeros_like(use_v)
    for k, p in enumerate(paths):
        if p and k < nb:
            for s, t in zip(p, p[1:]):
                (i, j, li), (i2, j2, l2) = s, t
                n = info[k]["n"]
                if l2 != li:
                    ub_v[j, i] += n
                elif j == j2:
                    ub_x[li, j, min(i, i2)] += n
                else:
                    ub_y[li, min(j, j2), i] += n
    ol = []
    for kind, use, cap, ub in (("x", use_x, cap_x, ub_x), ("y", use_y, cap_y, ub_y)):
        for li, a, b2 in zip(*np.nonzero(use > cap)):
            i, j = (b2, a) if kind == "x" else (b2, a)
            i2, j2 = (i + 1, j) if kind == "x" else (i, j + 1)
            pin = any((c in exempt) for c in ((i, j), (i2, j2)))
            ol.append({"edge": kind, "cell": [int(i), int(j)], "layer": g.b["layers"][li], "use": int(use[li, a, b2]),
                       "room": int(cap[li, a, b2]), "bundle_load": int(ub[li, a, b2]), "pin_cell": pin})
    for j, i in zip(*np.nonzero(use_v > vcap)):
        ol.append({"edge": "via", "cell": [int(i), int(j)], "use": int(use_v[j, i]), "room": int(vcap[j, i]),
                   "bundle_load": int(ub_v[j, i]), "pin_cell": (i, j) in exempt})
    stats["over_list"] = ol
    stats["over_pin"] = sum(1 for o in ol if o["pin_cell"])
    stats["over_mid"] = sum(1 for o in ol if not o["pin_cell"])
    out = []
    for k, p in enumerate(paths):
        if p is None:
            out.append(None)
            continue
        n = info[k]["n"]
        stretches, rows = [], []
        cur = [p[0]]
        for s, t in zip(p, p[1:]):
            if t[2] != s[2]:
                stretches.append({"layer": g.b["layers"][cur[0][2]], "cells": [[c[0], c[1]] for c in cur]})
                cx, cy = g.center(s[0], s[1])
                prv = p[max(p.index(s) - 1, 0)]
                dx, dy = s[0] - prv[0], s[1] - prv[1]
                rows.append({"cell": [s[0], s[1]], "xy": [round(cx, 2), round(cy, 2)], "from": g.b["layers"][s[2]],
                             "to": g.b["layers"][t[2]], "vias": n, "along": [dx, dy]})
                cur = [t]
            else:
                cur.append(t)
        stretches.append({"layer": g.b["layers"][cur[0][2]], "cells": [[c[0], c[1]] for c in cur]})
        out.append({"stretches": stretches, "via_rows": rows})
    return out, stats, order


def compare_designer(g, bundles, plans, des):
    """Where the plan's layer per stretch and via rows match the designer's wires of the same nets."""
    idx = {n: i for i, n in enumerate(des["nets"])}
    tot = dict(cells=0, near=0, same_layer=0, rows=0, rows_matched=0, d_clusters=0, d_matched=0, start_layer=0, end_layer=0,
               bundles=0)
    per = []
    lay = {n: i for i, n in enumerate(g.b["layers"])}
    for bd, pl in zip(bundles, plans):
        if pl is None:
            continue
        nets = {idx[n] for n in bd["nets"] if n in idx}
        dc = {}
        for t in des["tracks"]:
            if t[6] in nets:
                L = math.hypot(t[2] - t[0], t[3] - t[1])
                m = max(int(L / (g.cell / 2)), 1)
                for q in range(m + 1):
                    c = g.cell_of(t[0] + (t[2] - t[0]) * q / m, t[1] + (t[3] - t[1]) * q / m)
                    dc.setdefault(c, set()).add(t[5])
        dv = [g.cell_of(v[0], v[1]) for v in des["vias"] if v[4] in nets]
        clusters = []
        for c in dv:
            if not any(abs(c[0] - o[0]) <= 2 and abs(c[1] - o[1]) <= 2 for o in clusters):
                clusters.append(c)
        cells = [(c[0], c[1], lay[s["layer"]]) for s in pl["stretches"] for c in s["cells"]]
        near = same = 0
        for (i, j, li) in cells:
            ls = set()
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    ls |= dc.get((i + di, j + dj), set())
            if ls:
                near += 1
                same += li in ls
        rm = sum(1 for r in pl["via_rows"] if any(abs(r["cell"][0] - c[0]) <= 2 and abs(r["cell"][1] - c[1]) <= 2 for c in clusters))
        dm = sum(1 for c in clusters if any(abs(r["cell"][0] - c[0]) <= 2 and abs(r["cell"][1] - c[1]) <= 2 for r in pl["via_rows"]))
        first, last = pl["stretches"][0], pl["stretches"][-1]
        def dl(c):
            ls = set()
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    ls |= dc.get((c[0] + di, c[1] + dj), set())
            return ls
        sl = lay[first["layer"]] in dl(first["cells"][0])
        el = lay[last["layer"]] in dl(last["cells"][-1])
        per.append({"nets": bd["nets"][:3], "wires": bd["wires"], "cells": len(cells), "near": near, "same_layer": same,
                    "rows": len(pl["via_rows"]), "rows_matched": rm, "designer_via_clusters": len(clusters),
                    "designer_matched": dm, "start_layer_ok": sl, "end_layer_ok": el})
        for k, v in (("cells", len(cells)), ("near", near), ("same_layer", same), ("rows", len(pl["via_rows"])),
                     ("rows_matched", rm), ("d_clusters", len(clusters)), ("d_matched", dm), ("start_layer", sl),
                     ("end_layer", el), ("bundles", 1)):
            tot[k] += v
    return tot, per


# --- drawing: a tiny PNG writer (no PIL/matplotlib here) -------------------------------------------------------
COL = [(220, 40, 40), (40, 90, 230), (30, 170, 70), (230, 150, 20), (150, 60, 200), (0, 170, 170)]


def _png(path, img):
    h, w, _ = img.shape
    raw = b"".join(b"\x00" + img[y].tobytes() for y in range(h))
    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def draw(g, bundles, plans, path, max_px=1600):
    sc = min(max_px / (g.nx * g.cell), max_px / (g.ny * g.cell))
    W, H = int(g.nx * g.cell * sc) + 1, int(g.ny * g.cell * sc) + 1
    img = np.full((H, W, 3), 255, np.uint8)

    def px(x, y):
        return int((x - g.x0) * sc), int((y - g.y0) * sc)

    def line(x0, y0, x1, y1, col, t=1):
        a, b = px(x0, y0), px(x1, y1)
        m = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
        for q in range(m + 1):
            x, y = a[0] + (b[0] - a[0]) * q // m, a[1] + (b[1] - a[1]) * q // m
            img[max(y - t, 0):min(y + t + 1, H), max(x - t, 0):min(x + t + 1, W)] = col
    for e in g.b["edges"]:
        for q in range(0, len(e) - 3, 2):
            line(e[q], e[q + 1], e[q + 2], e[q + 3], (0, 0, 0))
    for p in g.b["pads"]:
        a, b = px(p[0] - p[2] / 2, p[1] - p[3] / 2), px(p[0] + p[2] / 2, p[1] + p[3] / 2)
        img[max(a[1], 0):b[1] + 1, max(a[0], 0):b[0] + 1] = (200, 200, 200)
    for bd, pl in zip(bundles, plans):
        if pl is None:
            continue
        t = 1 if bd["wires"] < 6 else 2
        for si, s in enumerate(pl["stretches"]):
            col = COL[g.b["layers"].index(s["layer"]) % len(COL)]
            pts = [g.center(*c) for c in s["cells"]]
            off = (hash(tuple(bd["nets"][:2])) % 5 - 2) * 0.35
            for a, b in zip(pts, pts[1:]):
                line(a[0] + off, a[1] + off, b[0] + off, b[1] + off, col, t)
        for r in pl["via_rows"]:
            x, y = r["xy"]
            dx, dy = r["along"]
            hl = 1.0 + 0.2 * r["vias"]
            if dx:
                line(x, y - hl, x, y + hl, (0, 0, 0), 2)
            else:
                line(x - hl, y, x + hl, y, (0, 0, 0), 2)
        for ends in (bd["ends_a"], bd["ends_b"]):
            x = sum(p[0] for p in ends) / len(ends)
            y = sum(p[1] for p in ends) / len(ends)
            a = px(x, y)
            img[max(a[1] - 3, 0):a[1] + 4, max(a[0] - 3, 0):a[0] + 4] = (0, 0, 0)
    _png(path, img)


def plan_board(input_path, out_dir, designer_path=None, cell=2.5, via_cost=2.0, util=None, png=True):
    A = _autopsy()
    tm = {}
    t = time.time()
    b = A.parse_board(Path(input_path))
    rules = A.board_rules(input_path)
    seg = A.ratsnest(b, max_pads=5000)
    found = A.find_bundles(b, input_path, seg)
    tm["load_and_find_bundles_s"] = round(time.time() - t, 2)
    t = time.time()
    g = Grid(b, rules, cell=cell, util=util)
    tm["grid_and_capacities_s"] = round(time.time() - t, 2)
    t = time.time()
    inb = set()
    for bd in found:
        for pa, pb in zip(bd["ends_a"], bd["ends_b"]):
            inb.add((tuple(pa), tuple(pb)))
            inb.add((tuple(pb), tuple(pa)))
    singles = []
    for s in seg:
        if A._is_power(b["nets"][s[4]]):
            continue
        pa, pb = (round(s[0], 2), round(s[1], 2)), (round(s[2], 2), round(s[3], 2))
        if (pa, pb) in inb:
            continue
        singles.append({"wires": 1, "ends_a": [list(pa)], "ends_b": [list(pb)], "nets": [b["nets"][s[4]]]})
    singles = singles[:2500]
    plans, stats, order = plan_bundles(g, found + singles, via_cost=via_cost, nbund=len(found))
    over_list = stats.pop("over_list")
    stats["singles"] = len(singles)
    stats["singles_unrouted"] = sum(1 for p in plans[len(found):] if p is None)
    stats["singles_with_via"] = sum(1 for p in plans[len(found):] if p and p["via_rows"])
    plans = plans[:len(found)]
    tm["plan_search_s"] = round(time.time() - t, 2)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    res = {"board": str(input_path), "rules": {k: rules[k] for k in ("clearance", "default_width", "via")},
           "grid": {"cell_mm": cell, "x0": g.x0, "y0": g.y0, "nx": g.nx, "ny": g.ny, "layers": b["layers"]}, "stats": stats,
           "bundles": [dict(nets=bd["nets"], wires=bd["wires"], a=bd["a"], b=bd["b"], order=bd["order"],
                            ends_a=bd["ends_a"], ends_b=bd["ends_b"], pitch_a=bd.get("pitch_a"), pitch_b=bd.get("pitch_b"), plan=pl)
                       for bd, pl in zip(found, plans)]}
    (out / "over.json").write_text(json.dumps(over_list))
    t = time.time()
    if png:
        draw(g, found, plans, out / "plan.png")
    tm["draw_s"] = round(time.time() - t, 2)
    if designer_path and Path(designer_path).exists():
        t = time.time()
        des = load_designer(A, designer_path, out)
        tot, per = compare_designer(g, found, plans, des)
        tm["compare_s"] = round(time.time() - t, 2)
        res["vs_designer"] = {"total": tot, "per_bundle": per}
    res["times"] = tm
    (out / "plan.json").write_text(json.dumps(res))
    return res
