"""E185 step 3: pick one of 4 via costs per board from board features, leave-one-board-out.

Rows: runs/builder/e185/rows/*__*.json ({board, cost, opens, partial:{score}, connections}).
Features: runs/builder/e185/features.json {board: {name: value}} (connections, crossings_per_conn, layers, density,
plane_layers, min_pad_pitch); missing ones are dropped. Model: ridge per cost on standardized features predicting
(opens - default opens) / connections; pick the cost with the lowest prediction, default unless it beats by a margin.
Prints the pick's total opens and mean partial score vs always-default and the best single global cost.
"""
import json
import sys
from pathlib import Path

import numpy as np

COSTS = ["default", "25", "12", "100"]
FEATS = ["connections", "crossings_per_conn", "layers", "density", "plane_layers", "min_pad_pitch"]


def tf(name, v):
    """Feature transform: connections enter as log(connections), so a board 4x larger than any training board is
    a step of 1.4 in log, not a 4x extrapolation."""
    return float(np.log(max(float(v), 1.0))) if name == "connections" else float(v)


def out_of_range(feats, train, targets, names=FEATS):
    """For each target board: the features (transformed) that lie outside the training boards' min..max."""
    res = {}
    for t in targets:
        bad = {}
        for f in names:
            vals = [tf(f, feats[b][f]) for b in train if feats.get(b, {}).get(f) is not None]
            v = feats.get(t, {}).get(f)
            if vals and v is not None and not (min(vals) <= tf(f, v) <= max(vals)):
                bad[f] = [round(tf(f, v), 3), [round(min(vals), 3), round(max(vals), 3)]]
        res[t] = bad
    return res


def table(rows, feats):
    """rows: list of dicts -> (boards, X, opens[board][cost], score[board][cost], conns)."""
    by = {}
    for r in rows:
        if r.get("opens") is None or "error" in r:
            continue
        by.setdefault(r["board"], {})[r["cost"]] = r
    boards = sorted(b for b, d in by.items() if all(c in d for c in COSTS))
    names = [f for f in FEATS if boards and all(f in feats.get(b, {}) for b in boards)]
    X = np.array([[tf(f, feats[b][f]) for f in names] for b in boards]) if names else np.zeros((len(boards), 0))
    opens = {b: {c: by[b][c]["opens"] for c in COSTS} for b in boards}
    score = {b: {c: (by[b][c].get("partial") or {}).get("score") or 0.0 for c in COSTS} for b in boards}
    conns = {b: by[b]["default"].get("connections") or 1 for b in boards}
    return boards, names, X, opens, score, conns


def fit_pick(Xtr, ytr, Xte, lam=1.0, margin=0.002):
    """ytr: (n, 4) regrets per cost (default col = 0). Returns index of picked cost for each row of Xte."""
    if Xtr.shape[1] == 0 or len(Xtr) < 3:
        mean = ytr.mean(0)
        return [int(np.argmin(mean)) if mean.min() < -margin else 0] * len(Xte)
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    A = np.hstack([(Xtr - mu) / sd, np.ones((len(Xtr), 1))])
    W = np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ ytr)
    P = np.hstack([(Xte - mu) / sd, np.ones((len(Xte), 1))]) @ W
    return [int(np.argmin(p)) if p.min() < -margin else 0 for p in P]


def evaluate(rows, feats, lam=1.0):
    boards, names, X, opens, score, conns = table(rows, feats)
    n = len(boards)
    if n < 2:
        return {"error": "need at least 2 complete boards", "boards": n}
    Y = np.array([[(opens[b][c] - opens[b]["default"]) / conns[b] for c in COSTS] for b in boards])
    picks = []
    for i in range(n):
        tr = [j for j in range(n) if j != i]
        picks.append(fit_pick(X[tr], Y[tr], X[i:i + 1], lam)[0])
    tot = lambda f: sum(f(b) for b in boards)
    res = {"boards": n, "features": names,
           "picks": {b: COSTS[p] for b, p in zip(boards, picks)},
           "model": {"opens": tot(lambda b: opens[b][COSTS[picks[boards.index(b)]]]),
                     "score": float(np.mean([score[b][COSTS[picks[boards.index(b)]]] for b in boards]))}}
    for c in COSTS:
        res["always_" + c] = {"opens": tot(lambda b: opens[b][c]), "score": float(np.mean([score[b][c] for b in boards]))}
    best = min(COSTS, key=lambda c: res["always_" + c]["opens"])
    res["best_global"] = best
    res["beats_default_and_global"] = (res["model"]["opens"] < res["always_default"]["opens"]
                                       and res["model"]["opens"] < res["always_" + best]["opens"]
                                       and res["model"]["score"] > res["always_default"]["score"]
                                       and res["model"]["score"] > res["always_" + best]["score"])
    return res


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1] / "runs/builder/e185"
    rows = [json.loads(f.read_text()) for f in sorted((root / "rows").glob("*__*.json"))]
    fp = root / "features.json"
    feats = json.loads(fp.read_text()) if fp.exists() else {}
    for r in rows:
        feats.setdefault(r["board"], {}).setdefault("connections", r.get("connections"))
    res = evaluate(rows, feats)
    targets = [b for b in feats if b not in {r["board"] for r in rows} and "error" not in feats[b]]
    train = sorted({r["board"] for r in rows})
    res["out_of_range"] = out_of_range(feats, train, targets)
    print("out of training range:", json.dumps(res["out_of_range"]))
    (root / "train.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "picks"}))
