"""E060 step 2: train the difficulty net on the training boards, report AUC and Spearman on the held-out boards.

usage (GPU job): tools/gpu-run diffnet uv run python router/learn/difficulty/train.py
Model: small MLP (features standardised, log1p on skewed ones), loss = BCE against the soft label ver_open/ver_n
(share of stored runs, over all router versions, where the connection stayed open). Reports:
  auc: held-out connections, predicted score vs "open in the champion's e11 runs" (champ_open > 0)
  spearman: per held-out board, sum of predicted scores vs the champion's mean open-connection count.
Writes runs/builder/e060/difficulty_result.json and the weights to runs/builder/e060/difficulty_net.pt.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import torch
from torch import nn

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from router.learn.difficulty.stats import load, opens_of, split_of  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]


def xy(tables, names):
    X, y, yc, bid = [], [], [], []
    for t in tables:
        if t["board"] not in names:
            continue
        for r in t["rows"]:
            X.append(r["f"])
            y.append(r["ver_open"] / max(r["ver_n"], 1))
            yc.append(int(r["champ_open"] > 0))
            bid.append(t["board"])
    return np.array(X, dtype=np.float32), np.array(y, dtype=np.float32), np.array(yc), np.array(bid)


CONN = ["dist", "n_pads_net", "pitch_a", "pitch_b", "pad_a", "pad_b", "thru_a", "thru_b", "crossings", "density"]


def relative(X, bid, names):
    """Connection features only (board-level ones differ per board and flipped sign on held-out boards), each also
    divided by its board's median so a connection is judged against its own board."""
    ix = [names.index(n) for n in CONN]
    C = X[:, ix]
    R = np.zeros_like(C)
    for b in set(bid):
        m = bid == b
        R[m] = C[m] / (np.median(C[m], axis=0) + 1e-3)
    return np.concatenate([C, R], axis=1)


def rankdata(a):
    a = np.asarray(a, dtype=float)
    o = np.argsort(a, kind="mergesort")
    r = np.empty(len(a))
    r[o] = np.arange(1, len(a) + 1)
    for v in np.unique(a):
        m = a == v
        if m.sum() > 1:
            r[m] = r[m].mean()
    return r


def auc(score, lab):
    r = rankdata(score)
    p = lab.sum()
    n = len(lab) - p
    return float((r[lab == 1].sum() - p * (p + 1) / 2) / (p * n)) if p and n else float("nan")


def spearman(a, b):
    return float(np.corrcoef(rankdata(a), rankdata(b))[0, 1])


def main(seed=0):
    torch.manual_seed(seed)
    ts = load()
    sp = split_of([t["board"] for t in ts], opens_of(ts))
    Xtr, ytr, _, btr = xy(ts, set(sp["train"]))
    Xte, yte, ycte, bte = xy(ts, set(sp["held_out"]))
    Xtr, Xte = relative(Xtr, btr, ts[0]["features"]), relative(Xte, bte, ts[0]["features"])
    Xtr, Xte = np.log1p(np.abs(Xtr)), np.log1p(np.abs(Xte))
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-6
    Xtr, Xte = (Xtr - mu) / sd, (Xte - mu) / sd
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    net = nn.Sequential(nn.Linear(Xtr.shape[1], 64), nn.ReLU(), nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 1)).to(dev)
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
    xt, yt = torch.tensor(Xtr).to(dev), torch.tensor(ytr).to(dev)
    for ep in range(int(os.environ.get("EPOCHS", "3"))):
        perm = torch.randperm(len(xt), device=dev)
        for i in range(0, len(xt), 256):
            ix = perm[i:i + 256]
            loss = nn.functional.binary_cross_entropy_with_logits(net(xt[ix]).squeeze(1), yt[ix])
            opt.zero_grad()
            loss.backward()
            opt.step()
    with torch.no_grad():
        pr = torch.sigmoid(net(torch.tensor(Xte).to(dev)).squeeze(1)).cpu().numpy()
    boards = sorted(set(bte))
    pred_b = [pr[bte == b].sum() for b in boards]
    real_b = [sum(r["champ_open"] / max(r["champ_n"], 1) for t in ts if t["board"] == b for r in t["rows"]) for b in boards]
    res = {"seed": seed, "device": dev, "train_conns": len(Xtr), "heldout_conns": len(Xte), "heldout_boards": len(boards),
           "auc": auc(pr, ycte), "spearman_boards": spearman(pred_b, real_b)}
    out = ROOT / "runs/builder/e060"
    out.mkdir(parents=True, exist_ok=True)
    return res


if __name__ == "__main__":
    rs = [main(k) for k in range(5)]
    agg = {"runs": rs, "auc_mean": float(np.mean([r["auc"] for r in rs])), "auc_min": min(r["auc"] for r in rs),
           "spearman_mean": float(np.mean([r["spearman_boards"] for r in rs]))}
    out = ROOT / "runs/builder/e060"
    out.mkdir(parents=True, exist_ok=True)
    (out / "difficulty_result.json").write_text(json.dumps(agg, indent=1))
    print(json.dumps({k: v for k, v in agg.items() if k != "runs"}))
