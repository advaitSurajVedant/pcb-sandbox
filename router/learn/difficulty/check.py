"""E060 step 4: honest end-to-end check of the difficulty net.

usage: uv run python router/learn/difficulty/check.py --split-seed <n> --seeds 5 --out <json>
Split seed 0 = split.json; any other value = fresh board-level split (stratified by open count, ~1 in 4 held out).
The epoch count is chosen from GRID by mean AUC over inner folds of the TRAINING boards only; the net is then
retrained on all training boards and the held-out boards are scored once. Prints one JSON line.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from router.learn.difficulty.stats import load, opens_of, split_of  # noqa: E402
from router.learn.difficulty.train import auc, relative, spearman, xy  # noqa: E402

GRID = [3, 5, 10, 15, 30]
FOLDS = 4


def fresh_split(names, opens, k):
    h = lambda n: hashlib.sha1(f"{k}:{n}".encode()).hexdigest()  # noqa: E731
    order = sorted(names, key=lambda n: (opens.get(n, 0), h(n)))
    held = sorted(order[k % 4::4])
    return {"held_out": held, "train": [n for n in names if n not in held]}


def fit_predict(ts, tr_names, te_names, epochs, seed):
    torch.manual_seed(seed)
    feats = ts[0]["features"]
    Xtr, ytr, _, btr = xy(ts, set(tr_names))
    Xte, _, yc, bte = xy(ts, set(te_names))
    Xtr, Xte = relative(Xtr, btr, feats), relative(Xte, bte, feats)
    Xtr, Xte = np.log1p(np.abs(Xtr)), np.log1p(np.abs(Xte))
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-6
    Xtr, Xte = (Xtr - mu) / sd, (Xte - mu) / sd
    net = nn.Sequential(nn.Linear(Xtr.shape[1], 64), nn.ReLU(), nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 1))
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
    xt, yt = torch.tensor(Xtr), torch.tensor(ytr)
    for _ in range(epochs):
        perm = torch.randperm(len(xt))
        for i in range(0, len(xt), 256):
            ix = perm[i:i + 256]
            loss = nn.functional.binary_cross_entropy_with_logits(net(xt[ix]).squeeze(1), yt[ix])
            opt.zero_grad()
            loss.backward()
            opt.step()
    with torch.no_grad():
        pr = torch.sigmoid(net(torch.tensor(Xte)).squeeze(1)).numpy()
    return pr, yc, bte


def choose_epochs(ts, train, seeds):
    names = sorted(train)
    folds = [names[f::FOLDS] for f in range(FOLDS)]
    score = {}
    for e in GRID:
        a = []
        for f in range(FOLDS):
            tr = [n for n in names if n not in folds[f]]
            for s in range(seeds):
                pr, yc, _ = fit_predict(ts, tr, folds[f], e, s)
                a.append(auc(pr, yc))
        score[e] = float(np.nanmean(a))
    return max(GRID, key=lambda e: score[e]), score


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split-seed", type=int, default=0)
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    ts = load()
    names = [t["board"] for t in ts]
    opens = opens_of(ts)
    sp = split_of(names, opens) if a.split_seed == 0 else fresh_split(names, opens, a.split_seed)
    ep, inner = choose_epochs(ts, sp["train"], min(a.seeds, 3))
    aucs, sps = [], []
    for s in range(a.seeds):
        pr, yc, bte = fit_predict(ts, sp["train"], sp["held_out"], ep, 100 + s)
        boards = sorted(set(bte))
        pred_b = [pr[bte == b].sum() for b in boards]
        real_b = [sum(r["champ_open"] / max(r["champ_n"], 1) for t in ts if t["board"] == b for r in t["rows"]) for b in boards]
        aucs.append(auc(pr, yc))
        sps.append(spearman(pred_b, real_b))
    res = {"split_seed": a.split_seed, "heldout_boards": len(sp["held_out"]), "epochs": ep,
           "inner_auc": {str(k): round(v, 4) for k, v in inner.items()},
           "auc_mean": round(float(np.mean(aucs)), 4), "auc_min": round(float(np.min(aucs)), 4),
           "spearman_mean": round(float(np.mean(sps)), 4)}
    res["met"] = "yes" if res["auc_mean"] >= 0.75 and res["spearman_mean"] >= 0.6 else "no"
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "inner_auc"}))


if __name__ == "__main__":
    main()
