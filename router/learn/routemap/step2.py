"""E063 step 2: train the route-map net per board split (CPU), route through the predicted map, score vs baselines.

usage: uv run python -m router.learn.routemap.step2
Epochs/lr picked on an inner split of the TRAINING boards (per-cell average precision). Writes runs/builder/e063/step2.json.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from router.learn.routemap import data as D  # noqa: E402
from router.learn.routemap.train import make_net  # noqa: E402

torch.set_num_threads(16)
MAXEP = 14


def aug(a, k, flip):
    a = np.rot90(a, k, axes=(-2, -1))
    return a[..., ::-1] if flip else a


def ap(p, y):
    p, y = p.ravel(), y.ravel()
    o = np.argsort(-p)
    yy = y[o].astype(np.float64)
    tp = np.cumsum(yy)
    return float((tp / np.arange(1, len(yy) + 1) * yy).sum() / max(yy.sum(), 1))


def predict(net, x):
    net.eval()
    out = []
    with torch.no_grad():
        for i in range(0, len(x), 32):
            out.append(torch.sigmoid(net(torch.tensor(x[i:i + 32], dtype=torch.float32))).numpy())
    return np.concatenate(out)


def train(x, y, xv, yv, lr, rng):
    net = make_net()
    opt = torch.optim.Adam(net.parameters(), lr)
    lossf = nn.BCEWithLogitsLoss(pos_weight=torch.tensor(20.0))
    hist, best = [], (-1, None, 0)
    for ep in range(1, MAXEP + 1):
        net.train()
        perm = rng.permutation(len(x))
        for i in range(0, len(perm), 16):
            idx = perm[i:i + 16]
            k, fl = int(rng.integers(4)), bool(rng.integers(2))
            xb = torch.tensor(np.ascontiguousarray(aug(x[idx], k, fl)), dtype=torch.float32)
            yb = torch.tensor(np.ascontiguousarray(aug(y[idx], k, fl)), dtype=torch.float32)
            opt.zero_grad()
            lossf(net(xb), yb).backward()
            opt.step()
        if xv is not None:
            a = ap(predict(net, xv), yv)
            hist.append(round(a, 4))
            if a > best[0]:
                best = (a, ep)
    return net, hist, best


def main():
    t0 = time.time()
    z = np.load(D.OUT / "data.npz")
    x, y, e, f, bd = z["x"], z["y"], z["e"], z["fold"], z["board"]
    rng = np.random.default_rng(0)
    res = []
    for fold in range(4):
        tr = np.where(f != fold)[0]
        te = np.where(f == fold)[0]
        tb = sorted(set(bd[tr]))
        vb = tb[(fold * 2) % len(tb)]  # one training board is the inner validation board
        itr = tr[bd[tr] != vb]
        iva = tr[bd[tr] == vb]
        sel = {}
        for lr in (1e-3, 3e-3):
            _, hist, best = train(x[itr], y[itr], x[iva], y[iva], lr, rng)
            sel[lr] = (best[0], best[1], hist)
        lr = max(sel, key=lambda k: sel[k][0])
        ep = sel[lr][1]
        # final fit on all training boards for the chosen epochs (fresh net, same recipe)
        net = make_net()
        opt = torch.optim.Adam(net.parameters(), lr)
        lossf = nn.BCEWithLogitsLoss(pos_weight=torch.tensor(20.0))
        for _ in range(ep):
            net.train()
            perm = rng.permutation(len(tr))
            for i in range(0, len(perm), 16):
                idx = tr[perm[i:i + 16]]
                k, fl = int(rng.integers(4)), bool(rng.integers(2))
                xb = torch.tensor(np.ascontiguousarray(aug(x[idx], k, fl)), dtype=torch.float32)
                yb = torch.tensor(np.ascontiguousarray(aug(y[idx], k, fl)), dtype=torch.float32)
                opt.zero_grad()
                lossf(net(xb), yb).backward()
                opt.step()
        pte = predict(net, x[te])
        ptr_s = tr[:80]
        ptr = predict(net, x[ptr_s])
        ap_te = float(np.mean([ap(pte[j], y[te[j]]) for j in range(len(te))]))
        ap_tr = float(np.mean([ap(ptr[j], y[ptr_s[j]]) for j in range(len(ptr))]))
        sc = {"net": [], "grid_1layer": [], "grid_2layer": [], "straight": []}
        for j, i in enumerate(te):
            p = pte[j].copy()
            cost = (0.05 - np.log(p + 0.001)).astype(np.float32)
            rt = D.routes(x[i], tuple(e[i][:2]), tuple(e[i][2:]), cost_map=cost)
            for k in sc:
                if rt.get(k) is not None:
                    s = D.score(rt[k], y[i])
                    if s:
                        sc[k].append(s)
        row = {"fold": fold, "test_n": int(len(te)), "lr": lr, "epochs": ep, "inner_ap": {str(k): round(v[0], 4) for k, v in sel.items()},
               "cell_ap_heldout": round(ap_te, 4), "cell_ap_train": round(ap_tr, 4)}
        for k, v in sc.items():
            row[k] = {"n": len(v), "cover": round(float(np.mean([a[0] for a in v])), 3) if v else None,
                      "lenratio": round(float(np.mean([a[1] for a in v])), 2) if v else None}
        # paired: net vs grid_1layer on conns where both exist (grid_1layer fails on some)
        res.append(row)
        print(json.dumps({"fold": fold, "net": row["net"], "g1": row["grid_1layer"], "t": round(time.time() - t0)}), flush=True)
    mean = {k: round(float(np.mean([r[k]["cover"] for r in res if r[k]["cover"] is not None])), 3) for k in ("net", "grid_1layer", "grid_2layer", "straight")}
    wins = sum(1 for r in res if r["net"]["cover"] is not None and r["net"]["cover"] > (r["grid_1layer"]["cover"] or 0))
    out = {"splits": res, "mean_cover": mean, "net_beats_grid1_splits": wins, "bar": 0.795,
           "verdict": "PASS" if mean["net"] >= 0.795 and wins >= 3 else "MISS", "seconds": round(time.time() - t0)}
    json.dump(out, open(D.OUT / "step2.json", "w"), indent=1)
    print(json.dumps({"mean_cover": mean, "wins": wins, "verdict": out["verdict"], "s": out["seconds"]}))


if __name__ == "__main__":
    main()
