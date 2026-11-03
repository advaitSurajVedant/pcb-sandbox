"""E316 step 3: fair headroom test. 5 folds grouped by board; rule vs binned-rate (threshold tuned on train)
vs class-balanced logistic regression. Writes runs/builder/e316/fair.json (one line per arm)."""
import json, random, statistics
import numpy as np

rows = json.load(open("runs/builder/e316/rows.json"))
boards = sorted({r["board"] for r in rows})
random.Random(316).shuffle(boards)
folds = [set(boards[i::5]) for i in range(5)]


def f1(y, p):
    tp = int(((y == 1) & (p == 1)).sum()); fp = int(((y == 0) & (p == 1)).sum()); fn = int(((y == 1) & (p == 0)).sum())
    return 2 * tp / max(1, 2 * tp + fp + fn)


def feats(rs):
    m = np.zeros((len(rs), 11))
    for i, r in enumerate(rs):
        c, w, l = r["f"]
        m[i, c] = 1; m[i, 4 + w] = 1; m[i, 7 + l] = 1; m[i, 10] = 1
    return m


def logreg(A, y, it=3000, lr=0.5, l2=1e-2):
    w = np.zeros(A.shape[1])
    sw = np.where(y == 1, 0.5 / max(1, y.sum()), 0.5 / max(1, (1 - y).sum())) * len(y)
    for _ in range(it):
        p = 1 / (1 + np.exp(-A @ w))
        w -= lr * (A.T @ (sw * (p - y)) / len(y) + l2 * w)
    return w


def tune(score, y):
    best = (-1, 0)
    for t in sorted(set(score.tolist())):
        v = f1(y, (score >= t).astype(int))
        if v > best[0]:
            best = (v, t)
    return best[1]


def pe(he, pt):
    e = [abs(p - r["t"]) for r, p in zip(he, pt) if r["has"] and r["t"] is not None and p is not None]
    return statistics.mean(e) if e else None


trf = []
res = {"rule": [], "rate_thr": [], "logreg": []}
pos = {k: [] for k in res}
for h in folds:
    tr = [r for r in rows if r["board"] not in h]
    he = [r for r in rows if r["board"] in h]
    ytr = np.array([r["has"] for r in tr]); yhe = np.array([r["has"] for r in he])
    gt = statistics.median([r["t"] for r in tr if r["has"] and r["t"] is not None])
    cnt = {}
    for r in tr:
        cnt.setdefault(tuple(r["f"]), []).append(r)
    rate = {k: sum(x["has"] for x in v) / len(v) for k, v in cnt.items()}
    med = {k: statistics.median([x["t"] for x in v if x["has"] and x["t"] is not None] or [gt]) for k, v in cnt.items()}
    sc = np.array([rate.get(tuple(r["f"]), ytr.mean()) for r in tr]); th = tune(sc, ytr)
    she = np.array([rate.get(tuple(r["f"]), ytr.mean()) for r in he])
    mt = [med.get(tuple(r["f"]), gt) for r in he]
    A = feats(tr); w = logreg(A, ytr.astype(float)); th2 = tune(A @ w, ytr)
    s_he = feats(he) @ w
    trf.append(f1(ytr, (A @ w >= th2).astype(int)))
    res["rule"].append(f1(yhe, np.array([r["rule_has"] for r in he]))); pos["rule"].append(pe(he, [r["rule_t"] for r in he]))
    res["rate_thr"].append(f1(yhe, (she >= th).astype(int))); pos["rate_thr"].append(pe(he, mt))
    res["logreg"].append(f1(yhe, (s_he >= th2).astype(int))); pos["logreg"].append(pe(he, mt))

out = {}
for k in res:
    pm = [p for p in pos[k] if p is not None]
    out[k] = {"held_f1_folds": [round(x, 3) for x in res[k]], "mean": round(float(np.mean(res[k])), 3),
              "poserr_mean": round(float(np.mean(pm)), 3) if pm else None}
best = max(("rate_thr", "logreg"), key=lambda k: out[k]["mean"])
wins = sum(1 for a, b in zip(res[best], res["rule"]) if a - b >= 0.10)
gain = out[best]["mean"] - out["rule"]["mean"]
out["verdict"] = {"best": best, "gain": round(gain, 3), "folds_with_10pt_gain": wins, "GO": bool(gain >= 0.10 and wins >= 4)}
with open("runs/builder/e316/fair.json", "w") as f:
    for k, v in out.items():
        f.write(json.dumps({k: v}) + "\n")
print("train_f1_logreg", round(float(np.mean(trf)), 3))
