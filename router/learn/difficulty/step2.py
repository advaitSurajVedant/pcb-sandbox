"""E062 step 2: difficulty net pre-trained on hardness, fitted on open labels, honest check on 4 board splits.

usage: uv run python -m router.learn.difficulty.step2   (CPU, minutes)
Variants: A no pre-training (control); B pre-trained on hardness of all 109 boards with copper; C pre-trained on the 19
designers' boards only. Pre-training target: z-scored [log detour ratio, via count] of routed connections (density is an
input feature so it is not in the target). Then the trunk is fine-tuned with a new head on the open labels (champion open
in e11 runs) of the split's training boards. Fine-tune epochs picked by inner folds of the training boards only.
Writes runs/builder/e062/step2.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from router.learn.difficulty.check import FOLDS, GRID, fresh_split  # noqa: E402
from router.learn.difficulty.stats import load, opens_of, split_of  # noqa: E402
from router.learn.difficulty.train import CONN, auc, relative, spearman, xy  # noqa: E402

SEEDS = 3
PRE_EPOCHS = 20


def prep(X, bid, feats):
    return np.log1p(np.abs(relative(X, bid, feats))).astype(np.float32)


def hardness_set():
    feats, X, Y, B, S = None, [], [], [], []
    for l in open(ROOT / "runs/builder/e062/hardness.jsonl"):
        t = json.loads(l)
        feats = t["features"]
        for r in t["rows"]:
            if r["routed"] and r["detour"] is not None:
                X.append(r["f"])
                Y.append([np.log(max(r["detour"], 1.0)), r["vias"]])
                B.append(t["board"])
                S.append(t["source"])
    return feats, np.array(X, dtype=np.float32), np.array(Y, dtype=np.float32), np.array(B), np.array(S)


def trunk(d):
    return nn.Sequential(nn.Linear(d, 64), nn.ReLU(), nn.Linear(64, 32), nn.ReLU())


def pretrain(H, mask, seed):
    feats, X, Y, B, S = H
    m = mask(S)
    Xp = prep(X[m], B[m], feats)
    mu, sd = Xp.mean(0), Xp.std(0) + 1e-6
    Yp = (Y[m] - Y[m].mean(0)) / (Y[m].std(0) + 1e-6)
    torch.manual_seed(seed)
    tr, head = trunk(Xp.shape[1]), nn.Linear(32, 2)
    opt = torch.optim.AdamW(list(tr.parameters()) + list(head.parameters()), 1e-3, weight_decay=1e-4)
    xt, yt = torch.tensor((Xp - mu) / sd), torch.tensor(Yp)
    for _ in range(PRE_EPOCHS):
        perm = torch.randperm(len(xt))
        for i in range(0, len(xt), 256):
            ix = perm[i:i + 256]
            loss = nn.functional.mse_loss(head(tr(xt[ix])), yt[ix])
            opt.zero_grad()
            loss.backward()
            opt.step()
    return tr.state_dict(), mu, sd, int(m.sum())


def fit_predict(ts, tr_names, te_names, epochs, seed, pre):
    feats = ts[0]["features"]
    Xtr, ytr, _, btr = xy(ts, set(tr_names))
    Xte, _, yc, bte = xy(ts, set(te_names))
    Xtr, Xte = prep(Xtr, btr, feats), prep(Xte, bte, feats)
    if pre is None:
        mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-6
    else:
        mu, sd = pre[1], pre[2]
    Xtr, Xte = (Xtr - mu) / sd, (Xte - mu) / sd
    torch.manual_seed(seed)
    tr = trunk(Xtr.shape[1])
    if pre is not None:
        tr.load_state_dict(pre[0])
    net = nn.Sequential(tr, nn.Linear(32, 1))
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


def choose(ts, train, pre):
    names = sorted(train)
    folds = [names[f::FOLDS] for f in range(FOLDS)]
    score = {}
    for e in GRID:
        a = []
        for f in range(FOLDS):
            tr = [n for n in names if n not in folds[f]]
            for s in range(2):
                pr, yc, _ = fit_predict(ts, tr, folds[f], e, s, pre)
                a.append(auc(pr, yc))
        score[e] = float(np.nanmean(a))
    return max(GRID, key=lambda e: score[e])


def flips(ts, sp):
    """Features whose single-feature AUC leaves 0.5 on the training side and crosses it on the held-out side."""
    feats = ts[0]["features"]
    out = []
    Xa, _, ya, ba = xy(ts, set(sp["train"]))
    Xb, _, yb, bb = xy(ts, set(sp["held_out"]))
    Xa, Xb = prep(Xa, ba, feats), prep(Xb, bb, feats)
    for i, n in enumerate(CONN + [c + "/med" for c in CONN]):
        a, b = auc(Xa[:, i], ya), auc(Xb[:, i], yb)
        if (a - 0.5) * (b - 0.5) < 0 and abs(a - 0.5) > 0.05:
            out.append(f"{n}: train {a:.2f} held {b:.2f}")
    return out


def main():
    ts = load()
    names = [t["board"] for t in ts]
    opens = opens_of(ts)
    H = hardness_set()
    pres = {"A": None}
    pres["B"] = pretrain(H, lambda S: np.ones(len(S), bool), 0)
    pres["C"] = pretrain(H, lambda S: S == "designer", 0)
    res = {"pretrain_rows": {"B": pres["B"][3], "C": pres["C"][3]}, "splits": {}}
    base = json.loads((ROOT / "runs/builder/e062/baselines.json").read_text())
    for k in range(4):
        sp = split_of(names, opens) if k == 0 else fresh_split(names, opens, k)
        row = {"flips": flips(ts, sp)}
        for v, pre in pres.items():
            ep = choose(ts, sp["train"], pre)
            aucs, sps = [], []
            for s in range(SEEDS):
                pr, yc, bte = fit_predict(ts, sp["train"], sp["held_out"], ep, 100 + s, pre)
                bs = sorted(set(bte))
                real = [sum(r["champ_open"] / max(r["champ_n"], 1) for t in ts if t["board"] == b for r in t["rows"]) for b in bs]
                aucs.append(auc(pr, yc))
                sps.append(spearman([pr[bte == b].sum() for b in bs], real))
            row[v] = {"epochs": ep, "auc": round(float(np.mean(aucs)), 4), "spearman": round(float(np.mean(sps)), 4)}
        row["baseline_best"] = max(({"f": f, **base[f][str(k)]} for f in ["dist", "crossings", "density", "n_pads_net"]),
                                   key=lambda d: d["auc"])
        res["splits"][str(k)] = row
        print(k, {v: (row[v]["auc"], row[v]["spearman"]) for v in pres}, row["baseline_best"]["f"], flush=True)
    res["mean"] = {}
    for v in pres:
        a = float(np.mean([res["splits"][str(k)][v]["auc"] for k in range(4)]))
        s = float(np.mean([res["splits"][str(k)][v]["spearman"] for k in range(4)]))
        ba = float(np.mean([res["splits"][str(k)]["baseline_best"]["auc"] for k in range(4)]))
        res["mean"][v] = {"auc": round(a, 4), "spearman": round(s, 4), "best_baseline_auc": round(ba, 4),
                          "pass": bool(a >= 0.75 and s >= 0.6 and a > ba)}
    (ROOT / "runs/builder/e062/step2.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res["mean"]))


if __name__ == "__main__":
    main()
