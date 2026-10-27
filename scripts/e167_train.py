"""E167 s3: via-open model (logistic + small MLP, torch) vs ratsnest-crossing baseline.

Split by board (leave-boards-out folds). Positive label by flag:
  --positive open_via   (default)
  --positive need_layer (open_via + via_done)
Output runs/builder/e167/train.json, one JSON line printed.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

FEATS = ["len", "cross", "dens0", "pitch0", "edge0", "mask0", "tht0",
         "dens1", "pitch1", "edge1", "mask1", "tht1", "layers", "board_conns"]
LOG = {"len", "dens0", "dens1", "board_conns", "cross"}
POS = {"open_via": {"open_via"}, "need_layer": {"open_via", "via_done"}}


def load_rows(rows_dir):
    rows = []
    for f in sorted(glob.glob(os.path.join(rows_dir, "*.jsonl"))):
        with open(f) as fh:
            rows += [json.loads(x) for x in fh if x.strip()]
    return rows


def feature_matrix(rows):
    X = np.array([[float(r.get(k, 0) or 0) for k in FEATS] for r in rows], dtype=np.float64)
    for i, k in enumerate(FEATS):
        if k in LOG:
            X[:, i] = np.log1p(np.maximum(X[:, i], 0))
    return X


def board_folds(boards, k):
    """Folds of whole boards: no board in two folds. k >= n boards -> leave one out."""
    ub = sorted(set(boards))
    k = max(2, min(k, len(ub)))
    folds = [[] for _ in range(k)]
    for i, b in enumerate(ub):
        folds[i % k].append(b)
    return [set(f) for f in folds if f]


def baseline_score(rows):
    """Plain ratsnest crossing count of the connection."""
    return np.array([float(r.get("cross", 0) or 0) for r in rows])


def auc(y, s):
    y = np.asarray(y)
    n1, n0 = int(y.sum()), int((1 - y).sum())
    if n1 == 0 or n0 == 0:
        return float("nan")
    order = np.argsort(s, kind="mergesort")
    ss = np.asarray(s)[order]
    ranks = np.empty(len(s))
    i = 0
    while i < len(ss):  # average ranks over ties
        j = i
        while j + 1 < len(ss) and ss[j + 1] == ss[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def topk_recall(y, s, n_conn):
    """Recall of positives in the top 50 (top 10 percent on boards under 500 connections)."""
    y = np.asarray(y)
    if y.sum() == 0:
        return float("nan")
    k = max(1, int(np.ceil(0.1 * len(y)))) if n_conn < 500 else 50
    # ties: stable order by index, so the baseline gets no free luck
    idx = np.argsort(-np.asarray(s), kind="mergesort")[:k]
    return float(y[idx].sum() / y.sum())


def fit_torch(Xtr, ytr, hidden, seed, epochs=200):
    import torch
    torch.manual_seed(seed)
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-6
    X = torch.tensor((Xtr - mu) / sd, dtype=torch.float32)
    y = torch.tensor(ytr, dtype=torch.float32)
    d = X.shape[1]
    net = (torch.nn.Linear(d, 1) if hidden == 0 else
           torch.nn.Sequential(torch.nn.Linear(d, hidden), torch.nn.ReLU(),
                               torch.nn.Linear(hidden, 1)))
    pos = max(float(y.sum()), 1.0)
    pw = torch.tensor((len(y) - float(y.sum())) / pos)  # class weight
    lossf = torch.nn.BCEWithLogitsLoss(pos_weight=pw)
    opt = torch.optim.Adam(net.parameters(), lr=0.02, weight_decay=1e-3)
    for _ in range(epochs):
        opt.zero_grad()
        loss = lossf(net(X).squeeze(1), y)
        loss.backward()
        opt.step()

    def predict(Xte):
        with torch.no_grad():
            return net(torch.tensor((Xte - mu) / sd, dtype=torch.float32)).squeeze(1).numpy()
    return predict


def run(rows, positive="open_via", k=0, seed=0):
    X = feature_matrix(rows)
    y = np.array([1 if r["label"] in POS[positive] else 0 for r in rows])
    boards = [r["board"] for r in rows]
    nb = len(set(boards))
    folds = board_folds(boards, k if k else nb)
    per = {}
    for held in folds:
        te = np.array([b in held for b in boards])
        tr = ~te
        scores = {"baseline": baseline_score([r for r, t in zip(rows, te) if t])}
        if y[tr].sum() > 0 and y[tr].sum() < tr.sum():
            scores["logistic"] = fit_torch(X[tr], y[tr], 0, seed)(X[te])
            scores["mlp"] = fit_torch(X[tr], y[tr], 16, seed)(X[te])
        for b in held:
            m = np.array([bb == b for bb in np.array(boards)[te]])
            yb = y[te][m]
            n_conn = int(len(yb))
            per[b] = {"n": n_conn, "pos": int(yb.sum())}
            for name, s in scores.items():
                per[b][name] = {"auc": auc(yb, s[m]), "recall": topk_recall(yb, s[m], n_conn)}
    return y, per


def summarize(per):
    out = {}
    for name in ("baseline", "logistic", "mlp"):
        a = [v[name]["auc"] for v in per.values() if name in v and v[name]["auc"] == v[name]["auc"]]
        r = [v[name]["recall"] for v in per.values() if name in v and v[name]["recall"] == v[name]["recall"]]
        out[name] = {"auc_mean": float(np.mean(a)) if a else None,
                     "recall_mean": float(np.mean(r)) if r else None, "boards_scored": len(a)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default="runs/builder/e167/rows")
    ap.add_argument("--out", default="runs/builder/e167/train.json")
    ap.add_argument("--positive", default="open_via", choices=sorted(POS))
    ap.add_argument("--folds", type=int, default=0, help="0 = leave one board out")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    rows = load_rows(a.rows)
    if not rows:
        print(json.dumps({"error": "no rows"}))
        return 1
    y, per = run(rows, a.positive, a.folds, a.seed)
    boards_pos = len({r["board"] for r, v in zip(rows, y) if v})
    res = {"positive": a.positive, "rows": len(rows), "boards": len({r["board"] for r in rows}),
           "gate": {"positive_rows": int(y.sum()), "boards_with_positive": boards_pos,
                    "pass": bool(y.sum() >= 1000 and boards_pos >= 40)},
           "summary": summarize(per), "per_board": per}
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps({k: res[k] for k in ("positive", "rows", "boards", "gate", "summary")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
