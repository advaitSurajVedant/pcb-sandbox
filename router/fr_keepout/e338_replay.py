"""E338 part A: replay the designer's wires of a lay group through the lay's blocking map (other nets' pads, edge band; no laid
wires). Returns per group: designer mm total, mm on cells the map calls blocked by reason, wires with a sealed end pad."""
import math
import numpy as np
from scipy.ndimage import binary_dilation

SEEN = set()


def replay(C):
    G, w, clr = C["G"], C["w"], C["clr"]
    Ww = w + 2 * clr
    skip = {u[2].GetNetCode() for u in C["uw"]}
    H, W, ridx = C["H"], C["W"], C["ridx"]
    lay = {}
    for L in (C["F_Cu"], C["B_Cu"]):
        pm = C["pad_mask"](L, skip, clr)
        ob = pm | C["edge"]
        fr = [~binary_dilation(ob, structure=C["line_elem"](d, Ww)) for d in range(8)]
        fp = [binary_dilation(pm, structure=C["line_elem"](d, Ww)) for d in range(8)]
        lay[L] = (fr, fp)
    m_ = w / 2 + clr - 0.03
    bx = {}
    for L in lay:
        bx[L] = np.array([[C["tomm"](b.GetLeft()) - m_, C["tomm"](b.GetRight()) + m_, C["tomm"](b.GetTop()) - m_, C["tomm"](b.GetBottom()) + m_]
                          for b in (pd.GetBoundingBox() for pd in C["allpads"] if pd.IsOnLayer(L) and pd.GetNetCode() not in skip)]).reshape(-1, 4)
    exact = 0.0
    tot = 0.0
    blk = {"pad": 0.0, "edge": 0.0}
    sealed = 0
    nw = 0
    for u in C["uw"]:
        _, _, p, q = u
        if p.GetNetname() in SEEN:
            continue
        SEEN.add(p.GetNetname())
        segs = [s for s in C["DT"].get(p.GetNetname(), {}).get("seg", []) if s[4] in lay]
        if not segs:
            continue
        nw += 1
        for x1, y1, x2, y2, L in segs:
            ln = math.hypot(x2 - x1, y2 - y1)
            if ln < 1e-6:
                continue
            d = int(round(math.atan2(y2 - y1, x2 - x1) / (math.pi / 4))) % 8
            fr, fp = lay[L]
            m = max(2, int(ln / (G / 2)))
            B = bx[L]
            for t in range(m):
                i, j = ridx(x1 + (x2 - x1) * (t + .5) / m, y1 + (y2 - y1) * (t + .5) / m)
                tot += ln / m
                px, py = x1 + (x2 - x1) * (t + .5) / m, y1 + (y2 - y1) * (t + .5) / m
                if len(B) and np.logical_and.reduce([B[:, 0] < px, px < B[:, 1], B[:, 2] < py, py < B[:, 3]]).any():
                    exact += ln / m
                ok = 0 <= i < H and 0 <= j < W
                if not ok or not fr[d][i, j]:
                    blk["pad" if ok and fp[d][i, j] else "edge"] += ln / m
        s = False
        for pd in (p, q):
            i, j = ridx(C["tomm"](pd.GetPosition().x), C["tomm"](pd.GetPosition().y))
            ls = [L for L in lay if pd.IsOnLayer(L)]
            if 0 <= i < H and 0 <= j < W and ls and not any(lay[L][0][d][i, j] for L in ls for d in range(8)):
                s = True
        sealed += s
    return dict(wires=nw, tot_mm=round(tot, 1), blocked_pad_mm=round(blk["pad"], 1), blocked_edge_mm=round(blk["edge"], 1), exact_mm=round(exact, 1), sealed=sealed)
