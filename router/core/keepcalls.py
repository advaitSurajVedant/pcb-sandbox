"""E212 step 3: per-wire keep call and per-bundle layer-change call for the core (default off).
arm 1 order-kind rule, 2 pin rule, 3 the MLP (runs/builder/e212/model). Thresholds fixed before the runs: keep if share >= 0.5,
layer change if p >= 0.5. Pure numpy (system python has no torch)."""
import json
import math
from pathlib import Path

import numpy as np

M = Path(__file__).resolve().parents[2] / "runs/builder/e212/model"
_C = {}


def feats(c, bd, pla, plb, dom, MM):
    n = bd["wires"]
    ea, eb = bd["ends_a"], bd["ends_b"]
    ca = (sum(e[0] for e in ea) / n, sum(e[1] for e in ea) / n)
    cb = (sum(e[0] for e in eb) / n, sum(e[1] for e in eb) / n)
    dist = math.dist(ca, cb)

    def rows2(e):
        return len({round(x, 1) for x, y in e}) > 1 and len({round(y, 1) for x, y in e}) > 1
    two = rows2(ea) or rows2(eb)
    apart = max(abs(a[1] - b[1]) + abs(a[0] - b[0]) for a in ea for b in ea)
    nets = set(bd["nets"])
    L2 = max(dist * dist, 1e-9)
    nobs = 0
    for p in c.b.GetPads():
        x, y = p.GetPosition().x / MM, p.GetPosition().y / MM
        t = ((x - ca[0]) * (cb[0] - ca[0]) + (y - ca[1]) * (cb[1] - ca[1])) / L2
        if 0.05 < t < 0.95 and math.hypot(x - ca[0] - t * (cb[0] - ca[0]), y - ca[1] - t * (cb[1] - ca[1])) < 2.0 \
                and p.GetNetname() not in nets:
            nobs += 1
    out = []
    for i in range(n):
        pol = int(any(bool(l and dom and l != dom) for l in (pla[i], plb[i])))
        out.append(dict(order=bd["order"], pitch_a=bd["pitch_a"], pitch_b=bd["pitch_b"], two_row=two, rows_apart=round(apart, 2),
                        pins_other_layer=pol, dist=dist, obstacles=nobs, nwires=n, idx=i, layers=c.b.GetCopperLayerCount()))
    return out


def _vec(r):
    o = [float(r["order"] == k) for k in ("same", "mirrored", "mixed")]
    return o + [r["pitch_a"], r["pitch_b"], float(r["two_row"]), r["rows_apart"], min(r["pins_other_layer"], 2),
                float(r["pins_other_layer"] > 0), np.log1p(r["dist"]), min(r["obstacles"], 20) / 20,
                np.log1p(r["nwires"]), r["idx"] / max(1, r["nwires"] - 1), r["layers"]]


def calls(arm, rows):
    """-> (keep [bool per wire], change bool for the bundle)"""
    sig = lambda z: 1 / (1 + np.exp(-z))  # noqa: E731
    if arm == 3:
        if "m" not in _C:
            _C["m"] = np.load(M / "mlp_np.npz")
        m = _C["m"]
        X = (np.array([_vec(r) for r in rows], dtype=np.float32) - m["mu"]) / m["sd"]
        o = 0
        for s in range(3):
            h = np.maximum(X @ m["W0_%d" % s].T + m["b0_%d" % s], 0)
            h = np.maximum(h @ m["W1_%d" % s].T + m["b1_%d" % s], 0)
            o = o + (h @ m["W2_%d" % s].T + m["b2_%d" % s]) / 3
        share, chg = sig(o[:, 0]), sig(o[:, 1])
    else:
        if "t" not in _C:
            _C["t"] = json.loads((M / "rules.json").read_text())
        t = _C["t"]
        if arm == 1:
            ks = [t.get(r["order"] + ("+2row" if r["two_row"] else ""), t["_all"]) for r in rows]
            share = np.array([k[0] for k in ks]); chg = np.array([k[1] for k in ks])
        else:
            share = np.full(len(rows), t["_all"][0]); chg = np.array([float(r["pins_other_layer"] > 0) for r in rows])
    keep = [bool(s >= 0.5) for s in share]
    return keep, bool(chg.mean() >= 0.5)
