"""E063: small conv net, crop (6 ch) -> per-cell route probability (2 layers). Smoke: 1 epoch on a tiny subset.

usage: uv run python -m router.learn.routemap.train
Trains on folds != 0, routes held-out fold 0 through the predicted map (A*, cost 0.1+2*(1-p)), scores like the baselines.
Writes runs/builder/e063/step1_smoke.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from router.learn.routemap import data as D  # noqa: E402


def make_net():
    def blk(i, o, d):
        return nn.Sequential(nn.Conv2d(i, o, 3, padding=d, dilation=d), nn.ReLU())
    return nn.Sequential(blk(D.NCH, 16, 1), blk(16, 32, 2), blk(32, 32, 4), blk(32, 32, 8), nn.Conv2d(32, 2, 1))


def main(fold=0, n_train=64, n_test=20, epochs=1):
    z = np.load(D.OUT / "data.npz")
    x, y, e, f = z["x"], z["y"], z["e"], z["fold"]
    tr = np.where(f != fold)[0][:n_train]
    te = np.where(f == fold)[0][:n_test]
    net = make_net()
    opt = torch.optim.Adam(net.parameters(), 1e-3)
    lossf = nn.BCEWithLogitsLoss(pos_weight=torch.tensor(20.0))
    loss = None
    for _ in range(epochs):
        for i in range(0, len(tr), 16):
            idx = tr[i:i + 16]
            xb = torch.tensor(x[idx], dtype=torch.float32)
            yb = torch.tensor(y[idx], dtype=torch.float32)
            opt.zero_grad()
            loss = lossf(net(xb), yb)
            loss.backward()
            opt.step()
    sc = {"net": [], "grid_2layer": []}
    with torch.no_grad():
        for i in te:
            p = torch.sigmoid(net(torch.tensor(x[i:i + 1], dtype=torch.float32)))[0].numpy()
            rt = D.routes(x[i], tuple(e[i][:2]), tuple(e[i][2:]), probs=p)
            for k in sc:
                if rt.get(k) is not None:
                    s = D.score(rt[k], y[i])
                    if s:
                        sc[k].append(s)
    sm = {}
    for k, v in sc.items():
        sm[k] = [round(float(np.mean([a[0] for a in v])), 3), round(float(np.mean([a[1] for a in v])), 2)] if v else None
    out = {"train_n": int(len(tr)), "test_n": int(len(te)), "epochs": epochs, "last_loss": float(loss),
           "params": sum(p.numel() for p in net.parameters()), "smoke_cover_lenratio": sm}
    json.dump(out, open(D.OUT / "step1_smoke.json", "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
