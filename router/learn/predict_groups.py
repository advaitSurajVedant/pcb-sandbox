"""pcb-3mqp part 2: learned replacement for router.fr_keepout.groups.find_groups (informational).

predict_groups(conns, pitch, model=None, threshold=None, max_lanes=24) -> same structure as find_groups:
  [{"conns": [ids], "nets": [...], "dir": (ux, uy)}] sorted widest first; conns are {"id","net","a","b"} (mm).
Pairs of different-net connections are candidates when both ends are within 5 mm, or the lines are within 10 deg,
<= 3 mm apart across and overlap >= 3 mm (as in router/learn/label_pairs.py). An MLP (model_v2.pt, geometry plus
board-context features only, so bare router connections suffice) scores each candidate; pairs with p >= threshold
are joined; bundles = connected components; a bundle over max_lanes is split into chunks ordered across the run
(like find_groups, which also orders by offset). `pitch` is unused by the model (it learned distances in mm) and is
kept so the call matches find_groups. Pure python + numpy; deterministic.
"""
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
MODEL = ROOT / "runs/builder/grouping-model/model_v2.npz"
CAND_D, CAND_ANG, CAND_OFF = 5.0, 10.0, 3.0
_cache = {}


def load_model(path=None):
    path = str(path or MODEL)
    if path not in _cache:
        z = np.load(path)
        w = [z[f"{k}{i}"].astype(np.float64) for i in (0, 2, 4) for k in ("w", "b")]
        _cache[path] = {"w": w, "mu": z["mu"].astype(np.float64), "sd": z["sd"].astype(np.float64),
                        "thr": float(z["thr"])}
    return _cache[path]


def _score(m, F):
    h = np.maximum(0, (F - m["mu"]) / m["sd"] @ m["w"][0].T + m["w"][1])
    h = np.maximum(0, h @ m["w"][2].T + m["w"][3])
    z = (h @ m["w"][4].T + m["w"][5])[:, 0]
    return 1 / (1 + np.exp(-z))


def candidates(conns):
    """[(i, j, geo9)] with geo9 = d_ss, d_ee, d_min_sum, cos, len_ratio, len_a, len_b, perp, proj_overlap."""
    lines = [(c["a"][0], c["a"][1], c["b"][0], c["b"][1]) for c in conns]
    cell = 8.0
    grid = defaultdict(list)
    for i, l in enumerate(lines):
        for gx in range(int((min(l[0], l[2]) - 5) // cell), int((max(l[0], l[2]) + 5) // cell) + 1):
            for gy in range(int((min(l[1], l[3]) - 5) // cell), int((max(l[1], l[3]) + 5) // cell) + 1):
                grid[(gx, gy)].append(i)
    cands = set()
    for lst in grid.values():
        for ii, i in enumerate(lst):
            for j in lst[ii + 1:]:
                if conns[i]["net"] != conns[j]["net"]:
                    cands.add((min(i, j), max(i, j)))
    ca = math.cos(math.radians(CAND_ANG))
    out = []
    for i, j in sorted(cands):
        li, lj = lines[i], lines[j]
        d_ss = math.hypot(li[0] - lj[0], li[1] - lj[1]) + math.hypot(li[2] - lj[2], li[3] - lj[3])
        d_cr = math.hypot(li[0] - lj[2], li[1] - lj[3]) + math.hypot(li[2] - lj[0], li[3] - lj[1])
        if d_cr < d_ss:
            lj = (lj[2], lj[3], lj[0], lj[1])
        d1 = math.hypot(li[0] - lj[0], li[1] - lj[1])
        d2 = math.hypot(li[2] - lj[2], li[3] - lj[3])
        La = math.hypot(li[2] - li[0], li[3] - li[1])
        Lb = math.hypot(lj[2] - lj[0], lj[3] - lj[1])
        if La < 1e-6 or Lb < 1e-6:
            continue
        ux, uy = (li[2] - li[0]) / La, (li[3] - li[1]) / La
        cosang = (ux * (lj[2] - lj[0]) + uy * (lj[3] - lj[1])) / Lb
        mx, my = (lj[0] + lj[2]) / 2 - li[0], (lj[1] + lj[3]) / 2 - li[1]
        perp = abs(-uy * mx + ux * my)
        t0 = (lj[0] - li[0]) * ux + (lj[1] - li[1]) * uy
        t1 = (lj[2] - li[0]) * ux + (lj[3] - li[1]) * uy
        pov = min(La, max(t0, t1)) - max(0.0, min(t0, t1))
        if (d1 <= CAND_D and d2 <= CAND_D) or (abs(cosang) >= ca and perp <= CAND_OFF and pov >= 3.0):
            out.append((i, j, [d1, d2, d1 + d2, cosang, min(La, Lb) / max(La, Lb), La, Lb, perp, pov]))
    return out


def pair_probs(conns, model=None):
    """[(i, j, p)] for every candidate pair."""
    m = load_model(model)
    cs = candidates(conns)
    if not cs:
        return [], m
    G = np.array([c[2] for c in cs], dtype=np.float64)
    med = max(float(np.median(np.concatenate([G[:, 5], G[:, 6]]))), 1e-3)
    rk = G[:, 2].argsort(kind="stable").argsort(kind="stable") / max(1, len(G) - 1)
    A = G.copy()
    for k in (0, 1, 2, 5, 6, 7, 8):
        A[:, k] = np.log1p(np.abs(A[:, k]))
    F = np.concatenate([A, np.log1p(G[:, 2] / med)[:, None], rk[:, None],
                        np.full((len(G), 1), math.log(max(2, len(conns))))], 1)
    p = _score(m, F)
    return [(c[0], c[1], float(q)) for c, q in zip(cs, p)], m


def predict_groups(conns, pitch=None, model=None, threshold=None, max_lanes=24, with_prob=False, net_parts=None):
    """net_parts (opt-in, pcb-ldt0 step 5): {net: set(part refs)}; then no model: a candidate pair is joined when its two
    nets share a part ("same_part" baseline of router/learn/grouping_torch.py)."""
    if net_parts is None:
        pp, m = pair_probs(conns, model)
        thr = m["thr"] if threshold is None else threshold
    else:
        pp = [(i, j, 1.0) for i, j, _ in candidates(conns)
              if net_parts.get(conns[i]["net"], set()) & net_parts.get(conns[j]["net"], set())]
        thr = 0.5
    n = len(conns)
    par = list(range(n))

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    keep = [(i, j, p) for i, j, p in pp if p >= thr]
    for i, j, _ in keep:
        par[f(i)] = f(j)
    comp = defaultdict(list)
    for i in sorted({i for i, j, _ in keep} | {j for i, j, _ in keep}):
        comp[f(i)].append(i)
    pm = defaultdict(list)
    for i, j, p in keep:
        pm[f(i)].append(p)
    out = []
    for root, members in comp.items():
        if len(members) < 2 or len({conns[i]["net"] for i in members}) < 2:
            continue
        sx = sy = 0.0
        ref = None
        for i in members:
            c = conns[i]
            vx, vy = c["b"][0] - c["a"][0], c["b"][1] - c["a"][1]
            if ref is None:
                ref = (vx, vy)
            if vx * ref[0] + vy * ref[1] < 0:
                vx, vy = -vx, -vy
            sx += vx
            sy += vy
        L = math.hypot(sx, sy) or 1.0
        ux, uy = sx / L, sy / L
        nx, ny = -uy, ux
        members.sort(key=lambda i: (((conns[i]["a"][0] + conns[i]["b"][0]) / 2) * nx +
                                    ((conns[i]["a"][1] + conns[i]["b"][1]) / 2) * ny, i))
        for s in range(0, len(members), max_lanes):
            chunk = members[s:s + max_lanes]
            if len({conns[i]["net"] for i in chunk}) < 2:
                continue
            g = {"conns": [conns[i]["id"] for i in chunk], "nets": sorted({conns[i]["net"] for i in chunk}),
                 "dir": (ux, uy)}
            if with_prob:
                g["p"] = float(np.mean(pm[root]))
            out.append(g)
    out.sort(key=lambda g: (-len(g["conns"]), g["conns"][0]))
    return out
