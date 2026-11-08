"""E423: the finisher's grid with each pair's own class gap, only inside a small region around the end pads of the net being laid;
elsewhere the grid keeps the board-wide largest gap (effective_clearance). Pad shapes are already exact in autopsy.Grid._pad; what
changes is the gap: max(board floor, class of the laid net, class of the owner), and the mask gap only next to another net's pad."""
import copy
import fnmatch
import json
import math
import re
from pathlib import Path

import numpy as np

from router.learn.viaspot import maze_finisher as MF

REGION = 1.0   # mm around an end pad


def net_gaps(routed, nets):
    """{net name: class clearance} from the .kicad_pro beside the board (classes + patterns); None where the class has none."""
    out = {}
    try:
        ns = json.loads(Path(routed).with_suffix(".kicad_pro").read_text()).get("net_settings", {})
    except (OSError, ValueError):
        return out
    cl = {c["name"]: c.get("clearance") for c in ns.get("classes", [])}
    base = cl.get("Default")
    pats = ns.get("netclass_patterns", [])
    for n in nets:
        g = base
        for p in pats:
            pat = p.get("pattern", "")
            if pat == n or fnmatch.fnmatchcase(n, pat):
                g = cl.get(p.get("netclass"), base)
                break
        out[n] = g if g is not None else base
    return out


def build_grid(A, b, width, via, edge, pitch, gap_of, mask, k_route, floor):
    """autopsy.Grid-like arrays for one laid net with owner-wise gaps."""
    G = A.Grid.__new__(A.Grid)
    G.b = b
    G.nl = len(b["layers"])
    xs, ys = [], []
    for e in b["edges"]:
        xs += e[0::2]
        ys += e[1::2]
    for p in b["pads"]:
        xs.append(p[0])
        ys.append(p[1])
    G.x0, G.y0 = min(xs) - 1.0, min(ys) - 1.0
    x1, y1 = max(xs) + 1.0, max(ys) + 1.0
    G.g = pitch
    G.W = int(math.ceil((x1 - G.x0) / G.g)) + 1
    G.H = int(math.ceil((y1 - G.y0) / G.g)) + 1
    G.clr, G.w, G.via, G.edge = floor, width, via, edge
    shape = (G.H, G.W)
    G.full = [np.zeros(shape, np.int32) for _ in range(G.nl)]
    G.pads = [np.zeros(shape, np.int32) for _ in range(G.nl)]
    G.vfull = np.zeros(shape, np.int32)
    G.vpads = np.zeros(shape, np.int32)
    rt = lambda k: gap_of(k) + width / 2
    rv = lambda k: gap_of(k) + via / 2
    for t in b["tracks"]:
        k = t[6] or -1
        G._capsule([G.full[t[5]]], k, t[0], t[1], t[2], t[3], t[4] / 2 + rt(k))
        G._capsule([G.vfull], k, t[0], t[1], t[2], t[3], t[4] / 2 + rv(k))
    for a in b.get("arcs") or []:
        pts = a[3]
        k = a[2] or -1
        for j in range(0, len(pts) - 2, 2):
            G._capsule([G.full[a[0]]], k, pts[j], pts[j + 1], pts[j + 2], pts[j + 3], a[1] / 2 + rt(k))
            G._capsule([G.vfull], k, pts[j], pts[j + 1], pts[j + 2], pts[j + 3], a[1] / 2 + rv(k))
    for v in b["vias"]:
        k = v[4] or -1
        G._disk([G.full[L] for L in range(G.nl) if v[5] & (1 << L)], k, v[0], v[1], v[2] / 2 + rt(k))
        G._disk([G.vfull], k, v[0], v[1], v[2] / 2 + rv(k))
    for p in b["pads"]:
        k = p[7] or -1
        m = mask if k != k_route else 0.0
        ls = [L for L in range(G.nl) if p[6] & (1 << L)]
        G._pad([G.full[L] for L in ls] + [G.pads[L] for L in ls], k, p, max(gap_of(k), m) + width / 2)
        G._pad([G.vfull, G.vpads], k, p, max(gap_of(k), m) + via / 2)
        if p[8]:
            others = [L for L in range(G.nl) if L not in ls]
            G._disk([G.full[L] for L in others] + [G.pads[L] for L in others], k, p[0], p[1], p[8] / 2 + rt(k))
    for z in b.get("zones") or []:
        k = z[1] or -1
        G._zone(G.full[z[0]], k, z[2], rt(k))
    er, ev = edge + width / 2, edge + via / 2
    for e in b["edges"]:
        for j in range(0, len(e) - 2, 2):
            G._capsule(G.full + G.pads, -1, e[j], e[j + 1], e[j + 2], e[j + 3], er)
            G._capsule([G.vfull, G.vpads], -1, e[j], e[j + 1], e[j + 2], e[j + 3], ev)
    G._outside()
    return G


class NearFinisher(MF.Finisher):
    """lay(o) as the Finisher does, on a grid that is the board-wide grid except within `region` of the open's two end pads,
    where it is the pair-gap grid (same pitch)."""

    def __init__(self, routed, inp, region=REGION):
        super().__init__(routed, inp)
        self.region = region
        self.names = list(self.b["nets"])
        self.gaps = net_gaps(routed, self.names)
        m = re.search(r"\(pad_to_mask_clearance ([\d.]+)\)", Path(inp).read_text(errors="replace"))
        self.mask = float(m.group(1)) if m else 0.0
        self.floor = float(self.A.board_rules(str(inp), None, routed=self.b)["clearance"])
        self._ctx = None

    def gap_fn(self, k_route):
        def cls(k):
            g = self.gaps.get(self.names[k]) if 0 <= k < len(self.names) else None
            return self.floor if g is None else g
        r = cls(k_route)
        return lambda k: max(self.floor, r, cls(k))

    def combined(self, o):
        k = self.idx[o["net"]]
        w = round(o["width"], 3)
        big = MF.Finisher.grid(self, w)
        key = ("near", w, k)
        if key not in self.grids:
            self.grids[key] = build_grid(self.A, self.b, w, max(self.rules["via"], self.vsize), self.rules["edge_clearance"],
                                         big.g, self.gap_fn(k), self.mask, k, self.rules["clearance"])
        small = self.grids[key]
        C = copy.copy(big)
        reg = np.zeros((big.H, big.W), bool)
        for e in (o["a"], o["b"]):
            pd = self.A._pad_at(self.pads_of.get(k, ()), *e)
            r = max(pd[2], pd[3]) / 2 + self.region
            win = big._window(pd[0] - r, pd[1] - r, pd[0] + r, pd[1] + r)
            if win:
                gx0, gx1, gy0, gy1, X, Y = win
                reg[gy0:gy1 + 1, gx0:gx1 + 1] |= ((X - pd[0]) ** 2 + (Y - pd[1]) ** 2 <= r * r)
        C.full = [np.where(reg, small.full[L], big.full[L]) for L in range(big.nl)]
        C.vfull = np.where(reg, small.vfull, big.vfull)
        return C, big

    def paint(self, net, w, segs, vias):
        near = {k: self.grids.pop(k) for k in list(self.grids) if isinstance(k, tuple)}   # pair grids are rebuilt per open
        try:
            super().paint(net, w, segs, vias)
        finally:
            pass
        self.near_dropped = len(near)

    def grid(self, w):
        if self._ctx is not None:
            return self._ctx
        return super().grid(w)

    def lay(self, o, **kw):
        self._ctx, _ = self.combined(o)
        try:
            return super().lay(o, **kw)
        finally:
            self._ctx = None
