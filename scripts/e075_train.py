"""E075 parts 2+3: 90th-percentile wire count per tile edge, tiny MLP (pinball loss), 5 folds split by board.
Run: uv run python scripts/e075_train.py   -> runs/builder/e075/fold{k}.pt, folds.json, heldout.json
"""
import glob
import json
import os
import random

import numpy as np
import torch

D = "runs/builder/e075"
Q = 0.9
dev = "cuda" if torch.cuda.is_available() else "cpu"


def prep(X):
    X = X.copy()
    # geom_cap, pads_a, pads_b -> log1p; others as is
    for i in (0, 1, 2):
        X[:, i] = np.log1p(X[:, i])
    X[:, 7] = np.log1p(np.maximum(X[:, 7], 0))
    return X


def main():
    files = sorted(glob.glob(f"{D}/labels/*.npz"))
    board = [os.path.basename(f)[:-4].split("__", 1)[1] for f in files]
    ub = sorted(set(board))
    random.Random(0).shuffle(ub)
    fold_of = {b: i % 5 for i, b in enumerate(ub)}
    data = {}
    for f, b in zip(files, board):
        z = np.load(f)
        data.setdefault(fold_of[b], []).append((z["X"], z["y"]))
    cat = {k: (np.concatenate([a for a, _ in v]), np.concatenate([c for _, c in v])) for k, v in data.items()}
    json.dump({str(k): sorted(b for b in ub if fold_of[b] == k) for k in range(5)}, open(f"{D}/folds.json", "w"))
    res = []
    for k in range(5):
        Xtr = np.concatenate([cat[j][0] for j in range(5) if j != k])
        ytr = np.concatenate([cat[j][1] for j in range(5) if j != k]).astype(np.float32)
        Xte, yte = cat[k]
        P = prep(Xtr)
        mu, sd = P.mean(0), P.std(0) + 1e-6
        net = torch.nn.Sequential(torch.nn.Linear(Xtr.shape[1], 64), torch.nn.ReLU(), torch.nn.Linear(64, 64),
                                  torch.nn.ReLU(), torch.nn.Linear(64, 1)).to(dev)
        xt = torch.tensor((P - mu) / sd, device=dev)
        yt = torch.tensor(ytr, device=dev)
        opt = torch.optim.Adam(net.parameters(), 2e-3)
        torch.manual_seed(k)
        n = len(xt)
        for ep in range(12):
            perm = torch.randperm(n, device=dev)
            for i in range(0, n, 8192):
                ix = perm[i:i + 8192]
                e = yt[ix] - net(xt[ix]).squeeze(1)
                loss = torch.maximum(Q * e, (Q - 1) * e).mean()
                opt.zero_grad()
                loss.backward()
                opt.step()
        with torch.no_grad():
            pred = net(torch.tensor((prep(Xte) - mu) / sd, device=dev)).squeeze(1).cpu().numpy()
        learned = np.ceil(np.maximum(pred, 0) - 1e-6)
        geom = Xte[:, 0]
        used = yte > 0
        torch.save(dict(state=net.state_dict(), mu=mu, sd=sd), f"{D}/fold{k}.pt")
        res.append(dict(fold=k, edges=int(len(yte)), used=int(used.sum()),
                        exceed_learned=float((yte[used] > learned[used]).mean()),
                        exceed_geom=float((yte[used] > geom[used]).mean()),
                        cap_learned_used=float(learned[used].mean()), cap_learned_unused=float(learned[~used].mean()),
                        cap_geom_used=float(geom[used].mean()), cap_geom_unused=float(geom[~used].mean()),
                        mean_wires_used=float(yte[used].mean())))
    tot = sum(r["used"] for r in res)
    agg = {k2: round(sum(r[k2] * r["used"] for r in res) / tot, 4) for k2 in ("exceed_learned", "exceed_geom")}
    for k2 in ("cap_learned_used", "cap_learned_unused", "cap_geom_used", "cap_geom_unused"):
        agg[k2] = round(float(np.mean([r[k2] for r in res])), 2)
    json.dump(dict(folds=res, pooled=agg, quantile=Q), open(f"{D}/heldout.json", "w"), indent=1)
    print(json.dumps(dict(pooled=agg, per_fold_learned=[round(r["exceed_learned"], 3) for r in res],
                          per_fold_geom=[round(r["exceed_geom"], 3) for r in res])))


main()
