"""Classical placer v1 (candidate placement-v1): legal by construction, then HPWL refinement on the same grid.

    uv run python -m router.place.placer INPUT.kicad_pcb FIXED.json OUT.kicad_pcb --budget-s 300

Method (all lengths mm):
  * pcbnew dump (router/place/pcb_ops.py): board area, footprint keep-outs, every part's courtyard box (else pad box)
    for rotations 0/90/180/270, pads with nets. The placer never reads a reference placement.
  * a grid (0.25 mm; coarser on very large boards) with one occupancy count per board side; a cell is blocked when it
    is outside the area, touched by an outline edge or hole edge, inside a keep-out, or touched by a fixed part's box.
    A free part's box is grown by a margin (0.05 mm) and snapped outward to cells, so cells that do not collide mean
    boxes that do not collide: the result is legal by construction (box >= courtyard polygon).
  * constructive placement: parts in connectivity order; each goes to the feasible (rotation, cell) of least added
    half-perimeter wirelength (separable in x and y, so a whole grid of candidates costs two 1-D arrays),
    ties pulled to the centroid of the fixed pins.
  * refinement sweeps: lift one part, put it at its best feasible cell (its old cell is a candidate, so HPWL never
    worsens), until a sweep gains <0.1 %, the sweep cap, or half the budget.
If some part has no feasible cell the grid is halved (down to 0.1 mm); if still none the summary says so, exit code 3,
and no board is written.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

from router.place import pcb_ops

MARGIN_MM = 0.05
MAX_TH = 12  # hole-pad rects per part and rotation checked on the other side (merged beyond this)
BIG_NET = 40  # nets with more pads than this do not pull (power rails)
CH_PER_PIN = 0.03  # v3 routing channel: each side of a free part's box grows by CH_PER_PIN * pads (signal pads), at most CH_MAX
CH_MAX = 0.5
EPS = 1e-9
MAX_NL = 16  # netless-contact rects per part, rotation and layer group (merged beyond this: conservative)


class NoRoom(RuntimeError):
    pass


def _even_odd(rings, ox, oy, g, H, W):
    """Boolean HxW mask of cell centres inside the rings (even-odd)."""
    par = np.zeros((H, W + 1), dtype=np.uint8)
    for ring in rings:
        n = len(ring)
        for k in range(n):
            x0, y0 = ring[k]
            x1, y1 = ring[(k + 1) % n]
            if y0 == y1:
                continue
            if y0 > y1:
                x0, y0, x1, y1 = x1, y1, x0, y0
            r0 = max(int(math.ceil((y0 - oy) / g - 0.5)), 0)
            r1 = min(int(math.ceil((y1 - oy) / g - 0.5)) - 1, H - 1)  # centre y in [y0, y1)
            if r1 < r0:
                continue
            rows = np.arange(r0, r1 + 1)
            yc = oy + (rows + 0.5) * g
            xs = x0 + (yc - y0) * (x1 - x0) / (y1 - y0)
            cols = np.clip(np.ceil((xs - ox) / g - 0.5).astype(int), 0, W)  # first cell with centre >= xs
            np.bitwise_xor.at(par, (rows, cols), 1)
    return (np.cumsum(par[:, :W], axis=1) % 2).astype(bool)


def _edge_cells(rings, ox, oy, g, H, W):
    m = np.zeros((H, W), dtype=bool)
    for ring in rings:
        n = len(ring)
        for k in range(n):
            x0, y0 = ring[k]
            x1, y1 = ring[(k + 1) % n]
            ln = math.hypot(x1 - x0, y1 - y0)
            steps = max(int(ln / (g / 4)) + 1, 2)
            t = np.linspace(0.0, 1.0, steps)
            ci = np.floor((x0 + (x1 - x0) * t - ox) / g).astype(int)
            cj = np.floor((y0 + (y1 - y0) * t - oy) / g).astype(int)
            ok = (ci >= 0) & (ci < W) & (cj >= 0) & (cj < H)
            m[cj[ok], ci[ok]] = True
    return m


def _cells(box, ox, oy, g, H, W):
    i0 = int(math.floor((box[0] - ox) / g + EPS))
    j0 = int(math.floor((box[1] - oy) / g + EPS))
    i1 = int(math.ceil((box[2] - ox) / g - EPS))
    j1 = int(math.ceil((box[3] - oy) / g - EPS))
    return max(i0, 0), max(j0, 0), min(i1, W), min(j1, H)


SHARE_MIN = 3  # pcb-0lqp: part pairs sharing this many required connections count as strongly tied


def share_from_required(path) -> dict:
    """{uuid: {uuid: n}} from an input.required.json: n = number of groups with pads of both parts."""
    out = defaultdict(lambda: defaultdict(int))
    for g in json.load(open(path))["groups"]:
        us = sorted({k.split("|")[0] for k in g})
        for a in us:
            for b in us:
                if a != b:
                    out[a][b] += 1
    return out


def fine_pitch(pads, pitch: float = 1.0, min_pads: int = 3) -> bool:
    """v10: a part with >= min_pads pads whose closest two pad centres are <= pitch mm apart (QFN, TSSOP, SOT-23)."""
    if len(pads) < min_pads:
        return False
    best = min(math.hypot(a[1] - b[1], a[2] - b[2]) for i, a in enumerate(pads) for b in pads[i + 1:])
    return best <= pitch + 1e-9


class Problem:
    def __init__(self, dump: dict, channel: float = 0.0, ic_extra: float = 0.0, edge_band: float = 0.0,
                 pair_w: float = 1.0, anchor_w: float = 1e-3, edge_clr: float = 0.0, share=None, share_w: float = 1.0, halo: float = 0.0):
        """share ({uuid: {uuid: n}}, pcb-0lqp): required connections two parts share; share_w != 1 weights the nets of
        part pairs sharing >= SHARE_MIN. channel: 0 = v2 margins (0.05 mm); 1 = full routing channels; between = scaled (the retry ladder in place())."""
        if not dump["area"]:
            raise NoRoom("no board area (outline not closed)")
        self.dump = dump
        self.share = share if (share and share_w != 1.0) else None  # pcb-0lqp: turn rule on with the weights
        self.parts = dump["parts"]
        self.free = [p for p in self.parts if p["free"]]
        self.fixed = [p for p in self.parts if not p["free"]]
        pts = np.array([pt for ring in dump["area"] for pt in ring])
        self.bbox = (pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max())
        # nets: fixed pins and the free parts' pins by rotation
        self.fixed_pins = defaultdict(list)
        for p in self.fixed:
            for n, x, y in p["pads"]:
                self.fixed_pins[n].append((x, y))
        self.net_size = defaultdict(int)
        for n, pl in self.fixed_pins.items():
            self.net_size[n] += len(pl)
        for p in self.free:
            for n, _, _ in p["var"][0]["pads"]:
                self.net_size[n] += 1
        # per free part, per rotation: {net: (dxmin, dxmax, dymin, dymax)} relative to the box corner
        self.mg = []  # per free part: margin of its box (mm); the box plus mg stays legal by construction
        self.big, self.wt = [], []  # pcb-bsz: part has more than 8 signal pads; per-part net weights (T4)
        self.edge_band, self.anchor_w = edge_band, anchor_w
        self.nl = "nlb" in dump  # v6: the dump carries netless copper items
        self.edge_clr = edge_clr  # v5: copper-to-edge clearance (mm) a free part's pads keep from the outline; 0 = off
        npins = []
        for p in self.free:
            npin = sum(1 for n, _, _ in p["var"][0]["pads"] if 2 <= self.net_size[n] <= BIG_NET)
            npins.append(npin)
            self.big.append(npin > 8)
            hx = 0.0
            if halo > 0 and fine_pitch(p["var"][0]["pads"]):  # pcb-6ixe (v10): escape halo for fine-pitch parts
                hx = halo * (min(1.0, channel) if channel > 0 else 0.0)
            self.mg.append(MARGIN_MM + channel * min(CH_MAX, CH_PER_PIN * npin) + (ic_extra if npin > 8 else 0.0) + hx)
        ic_nets = set()
        if pair_w != 1.0:
            for p in self.fixed:
                sig = [n for n, _, _ in p["pads"] if 2 <= self.net_size[n] <= BIG_NET]
                if len(sig) > 8:
                    ic_nets.update(sig)
            for q, p in enumerate(self.free):
                if self.big[q]:
                    ic_nets.update(n for n, _, _ in p["var"][0]["pads"] if 2 <= self.net_size[n] <= BIG_NET)
        for q, p in enumerate(self.free):
            if pair_w != 1.0 and npins[q] == 2:
                self.wt.append({n: pair_w for n, _, _ in p["var"][0]["pads"] if n in ic_nets})
            else:
                self.wt.append(None)
        if share and share_w != 1.0:
            pads_of = {p["uuid"]: set(n for n, _, _ in (p["var"][0]["pads"] if p["free"] else p["pads"])) for p in self.parts}
            for q, p in enumerate(self.free):
                add = {}
                for u2, c in share.get(p["uuid"], {}).items():
                    if c >= SHARE_MIN and u2 in pads_of:
                        for n in pads_of[p["uuid"]] & pads_of[u2]:
                            if 2 <= self.net_size[n] <= BIG_NET:
                                add[n] = share_w
                if add:
                    self.wt[q] = {**(self.wt[q] or {}), **add}
        self.pn = []
        for q, p in enumerate(self.free):
            m = self.mg[q]
            per_rot = []
            for v in p["var"]:
                bx = v["box"]
                d = {}
                for n, x, y in v["pads"]:
                    if self.net_size[n] < 2 or self.net_size[n] > BIG_NET:
                        continue
                    px, py = x - bx[0] + m, y - bx[1] + m
                    o = d.get(n)
                    d[n] = (px, px, py, py) if o is None else (min(o[0], px), max(o[1], px), min(o[2], py), max(o[3], py))
                per_rot.append(d)
            self.pn.append(per_rot)
        fx = [pt for pl in self.fixed_pins.values() for pt in pl]
        self.anchor = tuple(np.mean(fx, axis=0)) if fx else ((self.bbox[0] + self.bbox[2]) / 2, (self.bbox[1] + self.bbox[3]) / 2)
        self.nets_of = [set(n for d in per for n in d) for per in self.pn]


def _make_grid(prob: Problem, g: float):
    x0, y0, x1, y1 = prob.bbox
    ox, oy = x0 - g, y0 - g
    W, H = int(math.ceil((x1 - ox) / g)) + 2, int(math.ceil((y1 - oy) / g)) + 2
    inside = _even_odd(prob.dump["area"], ox, oy, g, H, W)
    blocked = ~inside | _edge_cells(prob.dump["area"], ox, oy, g, H, W)
    static = [blocked.copy(), blocked.copy()]
    for z in prob.dump["keepouts"]:
        zin = _even_odd(z["rings"], ox, oy, g, H, W) | _edge_cells(z["rings"], ox, oy, g, H, W)
        for s, key in ((0, "F"), (1, "B")):
            if z[key]:
                static[s] |= zin
    # solid[s]: copper that a through-hole pad of a free part on the other side must not touch (no keep-outs):
    # fixed parts' pads on side s, and fixed parts' hole pads on both sides
    solid = [np.zeros((H, W), dtype=bool), np.zeros((H, W), dtype=bool)]
    for p in prob.fixed:
        i0, j0, i1, j1 = _cells(p["box"], ox, oy, g, H, W)
        static[p["side"]][j0:j1, i0:i1] = True
        for t in p.get("cu", []):  # copper only: a part's courtyard is not copper
            a0, b0, a1, b1 = _cells(t, ox, oy, g, H, W)
            solid[p["side"]][b0:b1, a0:a1] = True
        for t in p.get("th", []):
            a0, b0, a1, b1 = _cells(t, ox, oy, g, H, W)
            for s_ in (0, 1):
                static[s_][b0:b1, a0:a1] = True
                solid[s_][b0:b1, a0:a1] = True
    return ox, oy, H, W, static, solid


class Placer:
    def __init__(self, prob: Problem, g: float, deadline: float):
        self.p, self.g, self.deadline = prob, g, deadline
        self.ox, self.oy, self.H, self.W, self.static, self.solid = _make_grid(prob, g)
        # pcb-bsz T3 (edge_band > 0): parts with more than 8 signal pads keep this band (mm) free to the board edge
        # when the board has room (bands band, band/2, then none)
        self.bands = []
        if prob.edge_band > 0 and any(prob.big):
            inside = _even_odd(prob.dump["area"], self.ox, self.oy, g, self.H, self.W)
            bad = (~inside | _edge_cells(prob.dump["area"], self.ox, self.oy, g, self.H, self.W)).astype(np.int32)
            for bw in (prob.edge_band, prob.edge_band / 2):
                n = int(math.ceil(bw / g))
                P = np.pad(bad, n)
                S = np.zeros((P.shape[0] + 1, P.shape[1] + 1), dtype=np.int32)
                np.cumsum(np.cumsum(P, axis=0, dtype=np.int32), axis=1, out=S[1:, 1:])
                k2 = 2 * n + 1
                win = S[k2:, k2:] - S[:-k2, k2:] - S[k2:, :-k2] + S[:-k2, :-k2]
                self.bands.append(win > 0)
        # v5 (edge_clr > 0): integral image of "outside or on an outline/hole edge" cells, padded with blocked cells
        self.ec_rects = None
        if prob.edge_clr > 0:
            ins = _even_odd(prob.dump["area"], self.ox, self.oy, g, self.H, self.W)
            bad = ~ins | _edge_cells(prob.dump["area"], self.ox, self.oy, g, self.H, self.W)
            self.ecP = int(math.ceil(prob.edge_clr / g)) + 3
            PB = np.pad(bad.astype(np.int32), self.ecP, constant_values=1)
            self.ecS = np.zeros((PB.shape[0] + 1, PB.shape[1] + 1), dtype=np.int32)
            np.cumsum(np.cumsum(PB, axis=0, dtype=np.int32), axis=1, out=self.ecS[1:, 1:])
            self.ec_rects = []
        self.edge_fb = {}  # part index -> True when its last placement ignored the edge clearance (no room)
        self.nl_on = bool(prob.nl)
        self.nl_fb = {}  # part index -> True when its last placement ignored netless copper (no room)
        self.occ = [np.zeros((self.H, self.W), dtype=np.int16) for _ in range(2)]
        n = len(prob.free)
        self.pos = [None] * n  # (rot, i, j)
        # cell footprint per part per rotation
        self.hw = []
        self.th = []  # per part, per rotation: hole-pad rects in cells relative to the part's corner (i0, j0, i1, j1)
        for q, p in enumerate(prob.free):
            m = prob.mg[q]
            row, trow = [], []
            for v in p["var"]:
                bx = v["box"]
                w, h = bx[2] - bx[0] + 2 * m, bx[3] - bx[1] + 2 * m
                wc, hc = int(math.ceil(w / g - EPS)), int(math.ceil(h / g - EPS))
                row.append((wc, hc))
                rects = set()
                for t in v.get("th", []):
                    r = (max(int(math.floor((m + t[0] - bx[0]) / g + EPS)), 0),
                         max(int(math.floor((m + t[1] - bx[1]) / g + EPS)), 0),
                         min(int(math.ceil((m + t[2] - bx[0]) / g - EPS)), wc),
                         min(int(math.ceil((m + t[3] - bx[1]) / g - EPS)), hc))
                    if r[2] > r[0] and r[3] > r[1]:
                        rects.add(r)
                rects = sorted(rects)
                if len(rects) > MAX_TH:  # merge neighbours (conservative: the merged rect covers more)
                    k = int(math.ceil(len(rects) / MAX_TH))
                    rects = [(min(q[0] for q in rects[a:a + k]), min(q[1] for q in rects[a:a + k]),
                              max(q[2] for q in rects[a:a + k]), max(q[3] for q in rects[a:a + k]))
                             for a in range(0, len(rects), k)]
                trow.append(rects)
            self.hw.append(row)
            self.th.append(trow)
            if self.ec_rects is not None:
                erow = []
                e = prob.edge_clr
                for v in p["var"]:
                    bx = v["box"]
                    rects = set()
                    for t in v.get("cu", []):
                        rects.add((int(math.floor((m + t[0] - bx[0] - e) / g + EPS)),
                                   int(math.floor((m + t[1] - bx[1] - e) / g + EPS)),
                                   int(math.ceil((m + t[2] - bx[0] + e) / g - EPS)),
                                   int(math.ceil((m + t[3] - bx[1] + e) / g - EPS))))
                    rects = sorted(rects)
                    if len(rects) > MAX_TH:
                        k = int(math.ceil(len(rects) / MAX_TH))
                        rects = [(min(q[0] for q in rects[a:a + k]), min(q[1] for q in rects[a:a + k]),
                                  max(q[2] for q in rects[a:a + k]), max(q[3] for q in rects[a:a + k]))
                                 for a in range(0, len(rects), k)]
                    erow.append(rects)
                self.ec_rects.append(erow)
        if self.nl_on:
            self._init_nl(prob, g)

    def _init_nl(self, prob, g):
        """v6: netless copper contact. Pads of a free part keep off netless copper-layer items (the board's, fixed parts',
        placed free parts'), and a free part's own netless items keep off every other part's pad copper. All rects are
        grown by half the clearance on both sides, snapped outward to cells, so cells that do not overlap mean >= clearance."""
        ox, oy, H, W = self.ox, self.oy, self.H, self.W
        nlst = [np.zeros((H, W), dtype=bool), np.zeros((H, W), dtype=bool)]  # netless copper by layer (static)
        fpad = [np.zeros((H, W), dtype=bool), np.zeros((H, W), dtype=bool)]  # fixed parts' pad copper by layer
        for s_, x0, y0, x1, y1 in prob.dump["nlb"]:
            a0, b0, a1, b1 = _cells((x0, y0, x1, y1), ox, oy, g, H, W)
            nlst[s_][b0:b1, a0:a1] = True
        for p in prob.fixed:
            for s_, x0, y0, x1, y1 in p.get("nlc", []):
                a0, b0, a1, b1 = _cells((x0, y0, x1, y1), ox, oy, g, H, W)
                nlst[s_][b0:b1, a0:a1] = True
            for x0, y0, x1, y1, m_ in p.get("cu2", []):
                a0, b0, a1, b1 = _cells((x0, y0, x1, y1), ox, oy, g, H, W)
                for s_ in (0, 1):
                    if m_ >> s_ & 1:
                        fpad[s_][b0:b1, a0:a1] = True
        # relative rects per free part and rotation, in cells from the part's corner (may lie outside its box)
        self.pr, self.ir = [], []
        ext = 0

        def rel(t, bx, m):
            return (int(math.floor((m + t[0] - bx[0]) / g + EPS)), int(math.floor((m + t[1] - bx[1]) / g + EPS)),
                    int(math.ceil((m + t[2] - bx[0]) / g - EPS)), int(math.ceil((m + t[3] - bx[1]) / g - EPS)))

        def merged(rs):
            rs = sorted(set(rs))
            if len(rs) > MAX_NL:
                k = int(math.ceil(len(rs) / MAX_NL))
                rs = [(min(q[0] for q in rs[a:a + k]), min(q[1] for q in rs[a:a + k]),
                       max(q[2] for q in rs[a:a + k]), max(q[3] for q in rs[a:a + k])) for a in range(0, len(rs), k)]
            return rs
        for q, p in enumerate(prob.free):
            m = prob.mg[q]
            prow, irow = [], []
            for r, v in enumerate(p["var"]):
                bx = v["box"]
                wc, hc = self.hw[q][r]
                pl_, il_ = [], []
                for m_ in (1, 2, 3):
                    for t in merged([rel(t, bx, m) for t in v.get("cu2", []) if t[4] == m_]):
                        pl_.append(t + (m_,))
                for s_ in (0, 1):
                    for t in merged([rel(t[1:], bx, m) for t in v.get("nlc", []) if t[0] == s_]):
                        il_.append(t + (s_,))
                for t in pl_ + il_:
                    ext = max(ext, -t[0], -t[1], t[2] - wc, t[3] - hc)
                prow.append(pl_)
                irow.append(il_)
            self.pr.append(prow)
            self.ir.append(irow)
        self.nlP = P = ext + 2
        self.nlst = [np.pad(a, P) for a in nlst]
        self.fpad = [np.pad(a, P) for a in fpad]
        self.pocc = [np.zeros((H + 2 * P, W + 2 * P), dtype=np.int16) for _ in range(2)]  # placed free parts' pads
        self.iocc = [np.zeros((H + 2 * P, W + 2 * P), dtype=np.int16) for _ in range(2)]  # placed free parts' items

    # pin coordinate of part k at (rot,i,j): corner + offset
    def corner(self, i, j):
        return self.ox + i * self.g, self.oy + j * self.g

    def _net_boxes(self, skip):
        """bbox of placed pins by net, ignoring part `skip` (fixed pins and the other placed free parts)."""
        nb = {}
        for n, pl in self.p.fixed_pins.items():
            if 2 <= self.p.net_size[n] <= BIG_NET:
                a = np.array(pl)
                nb[n] = [a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max()]
        for k, ps in enumerate(self.pos):
            if ps is None or k == skip:
                continue
            r, i, j = ps
            cx, cy = self.corner(i, j)
            for n, (xa, xb, ya, yb) in self.p.pn[k][r].items():
                b = nb.get(n)
                if b is None:
                    nb[n] = [cx + xa, cx + xb, cy + ya, cy + yb]
                else:
                    b[0], b[1] = min(b[0], cx + xa), max(b[1], cx + xb)
                    b[2], b[3] = min(b[2], cy + ya), max(b[3], cy + yb)
        return nb

    def _add(self, k, ps, sign):
        r, i, j = ps
        w, h = self.hw[k][r]
        side = self.p.free[k]["side"]
        self.occ[side][j:j + h, i:i + w] += sign
        for a0, b0, a1, b1 in self.th[k][r]:  # a hole pad has copper on the other side too
            self.occ[1 - side][j + b0:j + b1, i + a0:i + a1] += sign
        if self.nl_on:
            P = self.nlP
            for a0, b0, a1, b1, m_ in self.pr[k][r]:
                for s_ in (0, 1):
                    if m_ >> s_ & 1:
                        self.pocc[s_][P + j + b0:P + j + b1, P + i + a0:P + i + a1] += sign
            for a0, b0, a1, b1, s_ in self.ir[k][r]:
                self.iocc[s_][P + j + b0:P + j + b1, P + i + a0:P + i + a1] += sign

    def best(self, k, nb):
        for edge in ((True, False) if self.ec_rects is not None else (False,)):
            if self.bands and self.p.big[k]:
                for m in self.bands:
                    r = self._best(k, nb, m, edge)
                    if r is not None:
                        self.edge_fb[k] = self.ec_rects is not None and not edge
                        return r
            r = self._best(k, nb, None, edge)
            if r is not None:
                self.edge_fb[k] = self.ec_rects is not None and not edge
                return r
        return None

    def best_strict(self, k, nb):
        """v6: best cell of part k that keeps off netless copper (cell-conservative); None when there is none."""
        if self.bands and self.p.big[k]:
            for m in self.bands:
                r = self._best(k, nb, m, False, True)
                if r is not None:
                    return r
        return self._best(k, nb, None, False, True)

    def _contacts(self):
        """v6: free parts in exact contact (grown rects overlap) with netless copper or with a pad they must not touch."""
        st_items = [(t[1], t[2], t[3], t[4], t[0]) for t in self.p.dump["nlb"]]
        st_pads = []
        for p in self.p.fixed:
            st_items += [(t[1], t[2], t[3], t[4], t[0]) for t in p.get("nlc", [])]
            st_pads += [tuple(t) for t in p.get("cu2", [])]
        pads, items = [], []
        for k, p in enumerate(self.p.free):
            r, i, j = self.pos[k]
            cx, cy = self.corner(i, j)
            v = p["var"][r]
            ox_, oy_ = cx + self.p.mg[k] - v["box"][0], cy + self.p.mg[k] - v["box"][1]
            pads.append([(ox_ + t[0], oy_ + t[1], ox_ + t[2], oy_ + t[3], t[4]) for t in v.get("cu2", [])])
            items.append([(ox_ + t[1], oy_ + t[2], ox_ + t[3], oy_ + t[4], t[0]) for t in v.get("nlc", [])])

        def hit(a, b, side_item, mask_pad):
            return (a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3] and (mask_pad >> side_item) & 1)
        bad = set()
        for k in range(len(pads)):
            if any(hit(t, it, it[4], t[4]) for t in pads[k] for it in st_items):
                bad.add(k)
            if any(hit(t, it, it[4], t[4]) for it in items[k] for t in st_pads):
                bad.add(k)
        for k in range(len(pads)):
            if not items[k]:
                continue
            for l in range(len(pads)):
                if l != k and any(hit(t, it, it[4], t[4]) for it in items[k] for t in pads[l]):
                    bad.update((k, l))
        return bad

    def repair(self, rounds=3):
        """v6: from the v4 placement, re-place only the parts in contact, each at its best cell that keeps off netless
        copper (others stay). Returns (parts in contact before, parts still in contact after)."""
        bad = self._contacts()
        n0 = len(bad)
        for _ in range(rounds):
            if not bad or time.time() > self.deadline:
                break
            for k in sorted(bad):
                if k not in self._contacts():
                    continue
                old = self.pos[k]
                self._add(k, old, -1)
                r = self.best_strict(k, self._net_boxes(k))
                new = (r[1], r[2], r[3]) if r else old
                self.pos[k] = new
                self._add(k, new, 1)
            bad = self._contacts()
        return n0, len(bad)

    def _best(self, k, nb, band, edge=False, nl=False, only=None, near=None, topn=0):
        """Best feasible (cost, rot, i, j) for part k given the current occupancy; None if no feasible cell."""
        side = self.p.free[k]["side"]
        blk = (self.occ[side] > 0) | self.static[side]
        if band is not None:
            blk = blk | band
        S = np.zeros((self.H + 1, self.W + 1), dtype=np.int32)
        np.cumsum(np.cumsum(blk, axis=0, dtype=np.int32), axis=1, out=S[1:, 1:])
        blo = (self.occ[1 - side] > 0) | self.solid[1 - side]
        So = np.zeros((self.H + 1, self.W + 1), dtype=np.int32)
        np.cumsum(np.cumsum(blo, axis=0, dtype=np.int32), axis=1, out=So[1:, 1:])
        if nl:  # v6: integral images of what a pad must not touch (netless copper) and what an item must not touch (pads)
            Pn = self.nlP
            bn = [np.zeros((self.H + 2 * Pn + 1, self.W + 2 * Pn + 1), dtype=np.int32) for _ in range(4)]
            for s_ in (0, 1):
                np.cumsum(np.cumsum(self.nlst[s_] | (self.iocc[s_] > 0), axis=0, dtype=np.int32), axis=1, out=bn[s_][1:, 1:])
                np.cumsum(np.cumsum(self.fpad[s_] | (self.pocc[s_] > 0), axis=0, dtype=np.int32), axis=1, out=bn[2 + s_][1:, 1:])
        res = None
        allc = []
        ax, ay = self.p.anchor
        for r in (range(4) if only is None else (only,)):
            w, h = self.hw[k][r]
            if w > self.W or h > self.H:
                continue
            cnt = S[h:, w:] - S[:-h, w:] - S[h:, :-w] + S[:-h, :-w]
            feas = cnt == 0
            ni, nj = feas.shape[1], feas.shape[0]
            for a0, b0, a1, b1 in self.th[k][r]:
                if not feas.any():
                    break
                c2 = So[b1:b1 + nj, a1:a1 + ni] - So[b0:b0 + nj, a1:a1 + ni] - So[b1:b1 + nj, a0:a0 + ni] + So[b0:b0 + nj, a0:a0 + ni]
                feas &= c2 == 0
            if edge and feas.any():
                P, S2 = self.ecP, self.ecS
                for a0, b0, a1, b1 in self.ec_rects[k][r]:
                    if not feas.any():
                        break
                    c3 = (S2[P + b1:P + b1 + nj, P + a1:P + a1 + ni] - S2[P + b0:P + b0 + nj, P + a1:P + a1 + ni]
                          - S2[P + b1:P + b1 + nj, P + a0:P + a0 + ni] + S2[P + b0:P + b0 + nj, P + a0:P + a0 + ni])
                    feas &= c3 == 0
            if nl and feas.any():
                for a0, b0, a1, b1, m_ in self.pr[k][r]:  # own pads off netless copper
                    for s_ in (0, 1):
                        if m_ >> s_ & 1 and feas.any():
                            S3 = bn[s_]
                            c4 = (S3[Pn + b1:Pn + b1 + nj, Pn + a1:Pn + a1 + ni] - S3[Pn + b0:Pn + b0 + nj, Pn + a1:Pn + a1 + ni]
                                  - S3[Pn + b1:Pn + b1 + nj, Pn + a0:Pn + a0 + ni] + S3[Pn + b0:Pn + b0 + nj, Pn + a0:Pn + a0 + ni])
                            feas &= c4 == 0
                for a0, b0, a1, b1, s_ in self.ir[k][r]:  # own netless items off every pad
                    if feas.any():
                        S3 = bn[2 + s_]
                        c4 = (S3[Pn + b1:Pn + b1 + nj, Pn + a1:Pn + a1 + ni] - S3[Pn + b0:Pn + b0 + nj, Pn + a1:Pn + a1 + ni]
                              - S3[Pn + b1:Pn + b1 + nj, Pn + a0:Pn + a0 + ni] + S3[Pn + b0:Pn + b0 + nj, Pn + a0:Pn + a0 + ni])
                        feas &= c4 == 0
            if not feas.any():
                continue
            X = self.ox + np.arange(ni) * self.g
            Y = self.oy + np.arange(nj) * self.g
            cx = self.p.anchor_w * np.abs(X + w * self.g / 2 - ax)
            cy = self.p.anchor_w * np.abs(Y + h * self.g / 2 - ay)
            wt = self.p.wt[k]
            for n, (xa, xb, ya, yb) in self.p.pn[k][r].items():
                b = nb.get(n)
                if b is None:
                    continue
                if not wt:  # default path: the exact sum of placement-v4 (c28ee7c); another grouping rounds differently
                    cx = cx + np.maximum(b[1], X + xb) - np.minimum(b[0], X + xa) - (b[1] - b[0])
                    cy = cy + np.maximum(b[3], Y + yb) - np.minimum(b[2], Y + ya) - (b[3] - b[2])
                    continue
                wn = wt.get(n, 1.0)
                cx = cx + wn * (np.maximum(b[1], X + xb) - np.minimum(b[0], X + xa) - (b[1] - b[0]))
                cy = cy + wn * (np.maximum(b[3], Y + yb) - np.minimum(b[2], Y + ya) - (b[3] - b[2]))
            if near is not None:  # pcb-80j5: corner positions inside near = (x0, y0, x1, y1) only
                feas = feas & ((X >= near[0]) & (X <= near[2]))[None, :] & ((Y >= near[1]) & (Y <= near[3]))[:, None]
                if not feas.any():
                    continue
            tot = np.where(feas, cy[:, None] + cx[None, :], np.inf)
            if topn:
                flat = tot.ravel()
                m = min(topn, int(np.isfinite(flat).sum()))
                for idx in np.argpartition(flat, m - 1)[:m]:
                    j, i = divmod(int(idx), ni)
                    allc.append((float(flat[idx]), r, i, j))
                continue
            idx = int(np.argmin(tot))
            j, i = divmod(idx, ni)
            c = float(tot[j, i])
            if res is None or c < res[0] - 1e-12:
                res = (c, r, i, j)
        if topn:
            return sorted(allc)[:topn]
        return res

    def construct(self, mode=0):
        """mode 0: connectivity first, area second; mode 1: area first; mode >=2: area first, seeded shuffle."""
        prob, n = self.p, len(self.p.free)
        rng = np.random.default_rng(mode)
        jit = rng.random(n) * 0.3 if mode >= 2 else np.zeros(n)
        left = set(range(n))
        placed_nets = set(prob.fixed_pins)
        area = [(v["box"][2] - v["box"][0]) * (v["box"][3] - v["box"][1]) for v in (p["var"][0] for p in prob.free)]
        amax = max(area) if area else 1.0
        while left:
            if time.time() > self.deadline:
                raise NoRoom("deadline while constructing")
            if mode == 0:
                def key(q):
                    return (len(prob.nets_of[q] & placed_nets) + 0.5 * area[q] / amax, -q)
            else:
                def key(q):
                    return (area[q] / amax + jit[q], len(prob.nets_of[q] & placed_nets), -q)
            k = max(left, key=key)
            left.discard(k)
            r = self.best(k, self._net_boxes(-1))
            if r is None:
                raise NoRoom(f"no feasible cell for {prob.free[k]['ref']}")
            _, rot, i, j = r
            self.pos[k] = (rot, i, j)
            self._add(k, self.pos[k], 1)
            placed_nets |= prob.nets_of[k]

    def refine(self, sweeps=8, stop_frac=0.5):
        n = len(self.p.free)
        t_end = time.time() + max(0.0, (self.deadline - time.time()) * stop_frac)
        last = self.hpwl()
        done = 0
        for _ in range(sweeps):
            if time.time() > t_end:
                break
            for k in sorted(range(n), key=lambda q: -len(self.p.nets_of[q])):
                if time.time() > t_end:
                    break
                old = self.pos[k]
                self._add(k, old, -1)
                r = self.best(k, self._net_boxes(k))
                new = (r[1], r[2], r[3]) if r else old
                self.pos[k] = new
                self._add(k, new, 1)
            done += 1
            cur = self.hpwl()
            if last - cur < 1e-3 * max(last, 1.0):
                break
            last = cur
        return done

    def _abs_pads(self, q, pos, fixed=None):
        """{net: [(x, y)]} of a free part (index q at pos) or of a fixed part (dict `fixed`)."""
        if fixed is not None:
            d = defaultdict(list)
            for n, x, y in fixed["pads"]:
                d[n].append((x, y))
            return d
        r, i, j = pos
        p = self.p.free[q]
        cx, cy = self.corner(i, j)
        m, bx = self.p.mg[q], p["var"][r]["box"]
        d = defaultdict(list)
        for n, x, y in p["var"][r]["pads"]:
            d[n].append((cx + x - bx[0] + m, cy + y - bx[1] + m))
        return d

    @staticmethod
    def _lines(a, b):
        """straight lines from each pad of a to the nearest pad of b, per shared net (capped)."""
        out = []
        for n, pa in a.items():
            pb = b.get(n)
            if not pb:
                continue
            for x, y in pa[:12]:
                q = min(pb, key=lambda t: (t[0] - x) ** 2 + (t[1] - y) ** 2)
                out.append(((x, y), q))
        return out[:60]

    @staticmethod
    def crossings(lines):
        def o(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        n = 0
        for u in range(len(lines)):
            a, b = lines[u]
            for v in range(u + 1, len(lines)):
                c, d = lines[v]
                if a in (c, d) or b in (c, d):
                    continue
                if o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0:
                    n += 1
        return n

    def turn_pass(self):
        """pcb-0lqp turn rule: for each part pair sharing >= SHARE_MIN required connections, the smaller part takes the
        turn with the fewest crossings of the straight lines between the pair's shared pads (tie: shortest length),
        at its best legal cell for that turn. Returns the number of parts turned."""
        prob, share = self.p, self.p.share
        if not share:
            return 0
        idx = {p["uuid"]: q for q, p in enumerate(prob.free)}
        fixed = {p["uuid"]: p for p in prob.fixed}

        def npad(p):
            return len(p["var"][0]["pads"]) if p["free"] else len(p["pads"])
        turned = 0
        for k, p in enumerate(prob.free):
            if self.pos[k] is None or len(p["var"]) < 2:
                continue
            partners = []
            for u2, c in share.get(p["uuid"], {}).items():
                if c < SHARE_MIN:
                    continue
                if u2 in idx:
                    q = prob.free[idx[u2]]
                    if (npad(q), u2) <= (npad(p), p["uuid"]) or self.pos[idx[u2]] is None:
                        continue  # k is not the smaller part
                    partners.append(self._abs_pads(idx[u2], self.pos[idx[u2]]))
                elif u2 in fixed:
                    if npad(fixed[u2]) <= npad(p):
                        continue
                    partners.append(self._abs_pads(None, None, fixed[u2]))
            if not partners:
                continue

            def score(pos, k=k, partners=partners):
                mine = self._abs_pads(k, pos)
                cr, ln = 0, 0.0
                for pr in partners:
                    L = self._lines(mine, pr)
                    cr += self.crossings(L)
                    ln += sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in L)
                return (cr, ln)

            old = self.pos[k]
            best = (score(old), old)
            self._add(k, old, -1)
            nb = self._net_boxes(k)
            for r in range(len(p["var"])):
                if r == old[0]:
                    continue
                res = self._best(k, nb, None, False, False, only=r)
                if res is None:
                    continue
                cand = (res[1], res[2], res[3])
                sc = score(cand)
                if sc < best[0]:
                    best = (sc, cand)
            new = best[1]
            self.pos[k] = new
            self._add(k, new, 1)
            turned += new != old
        return turned

    def slot_swap(self, max_pass=5, t_end=None):
        """pcb-ffau (placement-v8): exchange the slots of free parts with the same footprint (same side, margin, boxes
        and pad geometry per rotation) when the exchange cuts crossings of the nets' straight minimum-tree lines and
        does not lengthen them. Each part takes the other's (rot, i, j), so legality is unchanged. Returns swaps made."""
        prob = self.p
        groups = defaultdict(list)
        for k, p in enumerate(prob.free):
            if self.pos[k] is None:
                continue
            key = (p["side"], round(prob.mg[k], 4), tuple(
                (tuple(round(c, 3) for c in v["box"]),
                 tuple(sorted((round(x, 3), round(y, 3)) for _n, x, y in v["pads"]))) for v in p["var"]))
            groups[key].append(k)
        groups = [g for g in groups.values() if len(g) >= 2]
        if not groups:
            return 0
        if t_end is None:
            t_end = self.deadline
        pts = defaultdict(dict)  # net -> {owner: [(x, y)]}; owner -1 = fixed parts
        for n, pl in prob.fixed_pins.items():
            pts[n][-1] = [tuple(t) for t in pl]
        for k in range(len(prob.free)):
            if self.pos[k] is None:
                continue
            for n, lst in self._abs_pads(k, self.pos[k]).items():
                pts[n][k] = lst
        cache = {}

        def netlines(n):
            v = cache.get(n)
            if v is None:
                P = list(dict.fromkeys(t for lst in pts[n].values() for t in lst))
                if len(P) < 2 or len(P) > BIG_NET:
                    v = np.zeros((0, 4))
                else:  # Prim minimum spanning tree
                    inn, rest, ed = [P[0]], P[1:], []
                    while rest:
                        bd, bi, bj = None, None, 0
                        for a in inn:
                            for jx, b in enumerate(rest):
                                d = (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
                                if bd is None or d < bd:
                                    bd, bi, bj = d, a, jx
                        b = rest.pop(bj)
                        ed.append((bi[0], bi[1], b[0], b[1]))
                        inn.append(b)
                    v = np.array(ed, dtype=float)
                cache[n] = v
            return v

        def orient(ax, ay, bx, by, cx, cy):
            return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)

        def count(A, B):
            a, b = A[:, None, :], B[None, :, :]
            d1 = orient(a[..., 0], a[..., 1], a[..., 2], a[..., 3], b[..., 0], b[..., 1])
            d2 = orient(a[..., 0], a[..., 1], a[..., 2], a[..., 3], b[..., 2], b[..., 3])
            d3 = orient(b[..., 0], b[..., 1], b[..., 2], b[..., 3], a[..., 0], a[..., 1])
            d4 = orient(b[..., 0], b[..., 1], b[..., 2], b[..., 3], a[..., 2], a[..., 3])
            return (d1 * d2 < 0) & (d3 * d4 < 0)

        def cost(nets):
            S = [netlines(n) for n in nets]
            S = [x for x in S if len(x)]
            if not S:
                return 0, 0.0
            S = np.concatenate(S)
            ns = set(nets)
            O = [netlines(n) for n in pts if n not in ns]
            O = [x for x in O if len(x)]
            c = int(count(S, np.concatenate(O)).sum()) if O else 0
            c += int(np.triu(count(S, S), 1).sum())
            return c, float(np.hypot(S[:, 0] - S[:, 2], S[:, 1] - S[:, 3]).sum())

        def move(k, pos):
            for n in list(pts):
                pts[n].pop(k, None)
            for n, lst in self._abs_pads(k, pos).items():
                pts[n][k] = lst

        made = 0
        for _ in range(max_pass):
            changed = 0
            for g in groups:
                for ia in range(len(g)):
                    for ib in range(ia + 1, len(g)):
                        if time.time() > t_end:
                            return made
                        a, b = g[ia], g[ib]
                        pa, pb = self.pos[a], self.pos[b]
                        na = [n for n in (set(prob.nets_of[a]) | set(prob.nets_of[b])) if n in pts]
                        if not na:
                            continue
                        c0, l0 = cost(na)
                        if c0 == 0:
                            continue
                        move(a, pb)
                        move(b, pa)
                        for n in na:
                            cache.pop(n, None)
                        c1, l1 = cost(na)
                        if c1 < c0 and l1 <= l0 + 1e-9:
                            self._add(a, pa, -1)
                            self._add(b, pb, -1)
                            self.pos[a], self.pos[b] = pb, pa
                            self._add(a, pb, 1)
                            self._add(b, pa, 1)
                            made += 1
                            changed += 1
                        else:
                            move(a, pa)
                            move(b, pb)
                            for n in na:
                                cache.pop(n, None)
            if not changed:
                break
        return made

    def plan(self):
        out = {}
        for k, p in enumerate(self.p.free):
            r, i, j = self.pos[k]
            cx, cy = self.corner(i, j)
            bx = p["var"][r]["box"]
            m = self.p.mg[k]
            out[p["uuid"]] = (cx + m - bx[0], cy + m - bx[1], 90 * r)
        return out

    def hpwl(self):
        return result_hpwl(self.p, self.pos, self)


def result_hpwl(prob: Problem, pos, pl: Placer) -> float:
    """Plain HPWL over all nets with >=2 pads (including power rails) for the placement `pos`."""
    pts = defaultdict(list)
    for n, pp in prob.fixed_pins.items():
        pts[n].extend(pp)
    for k, p in enumerate(prob.free):
        r, i, j = pos[k]
        cx, cy = pl.corner(i, j)
        bx = p["var"][r]["box"]
        for n, x, y in p["var"][r]["pads"]:
            pts[n].append((cx + prob.mg[k] + x - bx[0], cy + prob.mg[k] + y - bx[1]))
    tot = 0.0
    for pp in pts.values():
        if len(pp) >= 2:
            a = np.array(pp)
            tot += (a[:, 0].max() - a[:, 0].min()) + (a[:, 1].max() - a[:, 1].min())
    return float(tot)


def place(input_pcb: str, fixed_json: str, out_pcb: str, budget_s: float = 300.0, channel: float = 0.0,
          spread: float = 0.0, ic_margin: float = 0.0, edge_band: float = 0.0, pair_w: float = 1.0,
          anchor_w: float = 1e-3, sweeps_max: int = 8, copper_edge: bool = False,
          copper_contact: bool = False, required: str | None = None, share_w: float = 1.0,
          slot_swap: bool = False, corridor_room: bool = False, corridor_stats: bool = False, halo: float = 0.0,
          group_lineup: bool = False) -> dict:
    """copper_edge (v5): free parts' pads keep the board's copper-to-edge clearance from the outline; a part with no
    such cell is placed as v4 would and counted (summary edge_fallback). Off = placement-v4's code path exactly."""
    t0 = time.time()
    if copper_edge:
        try:
            s = _place(input_pcb, fixed_json, out_pcb, budget_s, channel, spread, ic_margin, edge_band, pair_w,
                       anchor_w, sweeps_max, True, copper_contact, required, share_w, slot_swap, corridor_room, corridor_stats, halo, group_lineup)
            return s
        except NoRoom:  # no legal placement with the clearance on any rung: v4's behaviour
            left = budget_s - (time.time() - t0)
            if left < 5:
                raise
            s = _place(input_pcb, fixed_json, out_pcb, left, channel, spread, ic_margin, edge_band, pair_w,
                       anchor_w, sweeps_max, False, copper_contact, required, share_w, slot_swap, corridor_room, corridor_stats, halo, group_lineup)
            s["edge_clr"] = 0.0
            s["edge_fallback"] = "all"
            return s
    return _place(input_pcb, fixed_json, out_pcb, budget_s, channel, spread, ic_margin, edge_band, pair_w,
                  anchor_w, sweeps_max, False, copper_contact, required, share_w, slot_swap, corridor_room, corridor_stats, halo, group_lineup)


def _place(input_pcb, fixed_json, out_pcb, budget_s, channel, spread, ic_margin, edge_band, pair_w, anchor_w,
           sweeps_max, copper_edge, copper_contact=False, required=None, share_w=1.0, slot_swap=False,
           corridor_room=False, corridor_stats=False, halo=0.0, group_lineup=False) -> dict:
    t0 = time.time()
    deadline = t0 + budget_s
    summary = {"ok": False, "input": str(input_pcb)}
    want_cr = bool((corridor_room or corridor_stats or group_lineup) and required)
    dump = pcb_ops.dump(input_pcb, fixed_json, netless=copper_contact, pad_keys=want_cr)
    ecl = float(dump.get("edge_clr", 0.0)) if copper_edge else 0.0
    share = share_from_required(required) if required and share_w != 1.0 else None
    prob = Problem(dump, 0.0, 0.0, edge_band, pair_w, anchor_w, ecl, share, share_w)
    summary["free"] = len(prob.free)
    if not prob.free:
        # pcb-yf8: nothing to place; the output is the input, unchanged
        Path(out_pcb).parent.mkdir(parents=True, exist_ok=True)
        if Path(input_pcb).resolve() != Path(out_pcb).resolve():
            shutil.copyfile(input_pcb, out_pcb)
        src_pro = Path(input_pcb).with_suffix(".kicad_pro")
        if src_pro.exists():
            shutil.copyfile(src_pro, Path(out_pcb).with_suffix(".kicad_pro"))
        summary.update(ok=True, grid=0.0, channel=0.0, sweeps=0, hpwl_construct=0.0, hpwl=0.0,
                       seconds=round(time.time() - t0, 1))
        return summary
    xs, ys = prob.bbox[2] - prob.bbox[0], prob.bbox[3] - prob.bbox[1]
    g0 = 0.25 if max(xs, ys) <= 250 else 0.5
    pl, err, used = None, None, 0.0
    # v3: routing channels (box margins grow with pin count). Ladder channel, channel/2, then v2's margins; the first
    # that has room at the base grid wins, so a board without room keeps its v2 placement.
    # pcb-x07 spread (default 0 = off, v3 output): channel scales above `channel` come first (spread, then midway),
    # so the free parts use the room the board has; the first that has room wins.
    up = [channel * s for s in (spread, (1 + spread) / 2)] if spread > 1 and channel > 0 else []
    for ch in up + [c for c in (channel, channel / 2) if c > 0] + [0.0]:
        # pcb-bsz T2: the extra box margin of big parts scales with the rung (none on the rung without channels)
        prob = Problem(dump, ch, ic_margin * min(1.0, ch / channel) if channel > 0 else 0.0, edge_band, pair_w, anchor_w, ecl, share, share_w, halo)
        for mode in range(8):
            try:
                pl = Placer(prob, g0, deadline)
                pl.construct(mode)
                err, used = None, ch
                break
            except NoRoom as e:
                err, pl = str(e), None
                if time.time() > deadline:
                    break
        if pl is not None or time.time() > deadline:
            break
    g = g0
    while pl is None and time.time() <= deadline and g > 0.1 + 1e-9:
        g = g / 2 if g > 0.2 else g - 0.05
        if g < 0.1 - 1e-9:
            break
        for mode in range(8):
            try:
                pl = Placer(prob, g, deadline)
                pl.construct(mode)
                err = None
                break
            except NoRoom as e:
                err, pl = str(e), None
                if time.time() > deadline:
                    break
    if pl is None:
        summary.update(error=err, seconds=round(time.time() - t0, 1))
        raise NoRoom(json.dumps(summary))
    hp0 = pl.hpwl()
    sweeps = pl.refine(sweeps_max)
    turned = pl.turn_pass() if prob.share else 0  # pcb-0lqp turn rule (flag on only)
    if prob.share:
        summary["turned"] = turned
    if slot_swap:  # pcb-ffau (placement-v8); off = v4..v7 output
        summary["swaps"] = pl.slot_swap()
    contact = pl.repair() if copper_contact and pl.nl_on else None  # v6: only parts in contact move
    if want_cr:  # pcb-80j5: stats only (no move) unless corridor_room
        from router.place import corridor_room as cr
        if cr.setup(pl, required):
            if corridor_room:
                summary["corridor"] = cr.room(pl, min(deadline, time.time() + max(5.0, (deadline - time.time()) * 0.8)))
            else:
                ng, npl, ln, _l = cr.score(pl)
                summary["corridor"] = {"groups": ng, "placed_after": npl, "len_after": round(ln, 1)}
        else:
            summary["corridor"] = {"error": "no pad keys or no required connections"}
    if group_lineup and want_cr:  # pcb-vxz9 (placement-v13); off = v4..v12 output
        from router.place import group_lineup as gl
        if gl.cr.setup(pl, required) if not hasattr(pl, "cr_eps") else bool(pl.cr_eps):
            summary["lineup"] = gl.lineup(pl, min(deadline, time.time() + max(5.0, (deadline - time.time()) * 0.8)))
        else:
            summary["lineup"] = {"error": "no pad keys or no required connections"}
    plan = pl.plan()
    Path(out_pcb).parent.mkdir(parents=True, exist_ok=True)
    pcb_ops.write(input_pcb, out_pcb, plan)
    src_pro = Path(input_pcb).with_suffix(".kicad_pro")
    if src_pro.exists():
        shutil.copyfile(src_pro, Path(out_pcb).with_suffix(".kicad_pro"))
    summary.update(ok=True, grid=g, channel=used, sweeps=sweeps, hpwl_construct=round(hp0, 1), hpwl=round(pl.hpwl(), 1),
                   seconds=round(time.time() - t0, 1))
    if copper_contact:
        summary.update(contact_parts=contact[0] if contact else 0, contact_fallback=contact[1] if contact else 0)
    if copper_edge:
        summary.update(edge_clr=ecl, edge_fallback=sum(1 for v in pl.edge_fb.values() if v))
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("fixed")
    ap.add_argument("out")
    ap.add_argument("--budget-s", type=float, default=300.0)
    ap.add_argument("--channel", type=float, default=0.0, help="routing channel scale; 0 = placement-v2 margins (default until v3 is registered)")
    ap.add_argument("--spread", type=float, default=0.0, help="pcb-x07: >1 tries channel*spread and channel*(1+spread)/2 before --channel; 0 = off")
    ap.add_argument("--ic-margin", type=float, default=0.0, help="pcb-bsz T2: extra box margin (mm) per side for parts with more than 8 signal pads, scaled by rung/channel; 0 = off")
    ap.add_argument("--edge-band", type=float, default=0.0, help="pcb-bsz T3: parts with more than 8 signal pads keep this band (mm) free to the board edge when there is room (then half); 0 = off")
    ap.add_argument("--pair-w", type=float, default=1.0, help="pcb-bsz T4: net weight of a 2-signal-pad part's nets that touch a part with more than 8 signal pads; 1 = off")
    ap.add_argument("--anchor-w", type=float, default=1e-3, help="pcb-bsz: weight of the pull to the centroid of the fixed pins (tie-break)")
    ap.add_argument("--sweeps", type=int, default=8, help="pcb-bsz: refinement sweep cap (0 = constructive placement only)")
    ap.add_argument("--copper-edge", action="store_true", help="v5: free parts' pads keep the board's copper-to-edge clearance from the outline (a part with no such cell is placed as v4 and counted); off = v4")
    ap.add_argument("--copper-contact", action="store_true", help="v6: free parts' pads keep off netless copper-layer items (other parts', board text/graphics) and their own netless items keep off other parts' pads; a part with no such cell is placed as v4 and counted (contact_fallback); off = v4")
    ap.add_argument("--required", default=None, help="pcb-0lqp: input.required.json (read-only); with --share-w != 1 weights nets of part pairs sharing >= 3 required connections")
    ap.add_argument("--share-w", type=float, default=1.0, help="pcb-0lqp: net weight for tied part pairs; 1 = off")
    ap.add_argument("--corridor-room", action="store_true", help="pcb-80j5 (v9): needs --required; parts at the ends of groups with no corridor try nearby legal cells and turns, kept when corridors placed rise and required length rises <= 2%%; off = v4..v8")
    ap.add_argument("--halo", type=float, default=0.0, help="pcb-6ixe (v10): extra box margin (mm) per side for parts with pad pitch <= 1 mm (QFN, SOT-23, TSSOP), scaled by rung/channel; 0 = off = v4..v9")
    ap.add_argument("--slot-swap", action="store_true", help="pcb-ffau (v8): swap same-footprint free parts between their spots when that cuts crossings of net lines without lengthening them; off = v4..v7")
    ap.add_argument("--group-lineup", action="store_true", help="pcb-vxz9 (v13): needs --required; the smaller part of each connection group tries 4 turns and slides to cut crossings of the group's straight lines; off = v4..v12")
    a = ap.parse_args(argv)
    try:
        s = place(a.input, a.fixed, a.out, a.budget_s, a.channel, a.spread, a.ic_margin, a.edge_band, a.pair_w,
                  a.anchor_w, a.sweeps, a.copper_edge, a.copper_contact, a.required, a.share_w, a.slot_swap, a.corridor_room, halo=a.halo, group_lineup=a.group_lineup)
    except NoRoom as e:
        msg = str(e)
        try:
            s = json.loads(msg)
        except ValueError:
            s = {"ok": False, "error": msg}
        print(json.dumps(s))
        return 3
    except pcb_ops.PcbOpError as e:
        print(json.dumps({"ok": False, "error": str(e)}))
        return 2
    print(json.dumps(s))
    return 0


if __name__ == "__main__":
    sys.exit(main())
