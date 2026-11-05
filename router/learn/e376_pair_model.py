"""E376 step 2: fit pair models (numpy ridge, numpy gradient-boosted trees) on the designer pair table (train boards),
pick by board-grouped CV on train, compare with the adjacent-pin rule on dev at the same number of pairs per board.
Usage: uv run python router/learn/e376_pair_model.py   (writes runs/builder/e376/model_*.json|csv)"""
import csv, json, math
from pathlib import Path
import numpy as np

D = Path("runs/builder/e376")
NUM = ["pitch_a", "pitch_b", "two_row_a", "two_row_b", "cross_row_a", "cross_row_b", "name_adj", "name_same_stem", "dist",
       "rank_a", "rank_b", "n_conn", "part_pins_a", "part_pins_b", "rule"]


def load(p):
    return list(csv.DictReader(open(p)))


def feats(rows, cats):
    X = []
    for r in rows:
        v = [float(r[c]) for c in NUM] + [math.log1p(float(r["dist"])), float(r["rule"]) * float(r["two_row_a"])]
        for col, vals in cats.items():
            v += [1.0 if r[col] == x else 0.0 for x in vals]
        X.append(v)
    return np.array(X)


def cats_of(rows):
    out = {}
    for col in ("order_pair", "order_part", "type_a", "type_b"):
        cnt = {}
        for r in rows:
            cnt[r[col]] = cnt.get(r[col], 0) + 1
        out[col] = sorted(k for k, c in cnt.items() if c >= 15)
    return out


class Ridge:
    def __init__(self, lam): self.lam = lam
    def fit(self, X, y):
        self.m, self.s = X.mean(0), X.std(0) + 1e-9
        Z = np.c_[(X - self.m) / self.s, np.ones(len(X))]
        A = Z.T @ Z + self.lam * np.eye(Z.shape[1]); A[-1, -1] -= self.lam
        self.w = np.linalg.solve(A, Z.T @ y); return self
    def predict(self, X): return np.c_[(X - self.m) / self.s, np.ones(len(X))] @ self.w


class GBT:
    """gradient boosting, squared loss, depth-limited trees, quantile thresholds."""
    def __init__(self, n=150, depth=3, lr=0.08, leaf=15): self.n, self.depth, self.lr, self.leaf = n, depth, lr, leaf
    def _tree(self, X, r, d):
        if d == 0 or len(r) < 2 * self.leaf: return float(r.mean())
        best = None; tot = r.sum(); n = len(r)
        for j in range(X.shape[1]):
            xs = X[:, j]; qs = np.unique(np.quantile(xs, np.linspace(.05, .95, 19)))
            for t in qs:
                m = xs <= t; nl = m.sum()
                if nl < self.leaf or n - nl < self.leaf: continue
                sl = r[m].sum(); g = sl * sl / nl + (tot - sl) ** 2 / (n - nl)
                if best is None or g > best[0]: best = (g, j, t)
        if best is None: return float(r.mean())
        _, j, t = best; m = X[:, j] <= t
        return (j, t, self._tree(X[m], r[m], d - 1), self._tree(X[~m], r[~m], d - 1))
    def _pred(self, t, x):
        while isinstance(t, tuple): t = t[2] if x[t[0]] <= t[1] else t[3]
        return t
    def fit(self, X, y):
        self.b = y.mean(); p = np.full(len(y), self.b); self.trees = []
        for _ in range(self.n):
            t = self._tree(X, y - p, self.depth); self.trees.append(t)
            p += self.lr * np.array([self._pred(t, x) for x in X])
        return self
    def predict(self, X):
        return self.b + self.lr * sum(np.array([self._pred(t, x) for x in X]) for t in self.trees)


def covered(rows, score, ks):
    """per board take the top-k pairs by score (k = ks[board]); return picked mask."""
    pick = np.zeros(len(rows), bool); by = {}
    for i, r in enumerate(rows): by.setdefault(r["board"], []).append(i)
    for b, idx in by.items():
        k = ks[b]; o = sorted(idx, key=lambda i: -score[i])[:k]; pick[o] = True
    return pick


def shares(rows, pick):
    lab = np.array([float(r["label"]) for r in rows])
    tw = np.array([bool(int(r["two_row_a"]) or int(r["two_row_b"])) for r in rows]); mx = np.array([r["order_part"] == "mixed" for r in rows])
    f = lambda m: float(lab[pick & m].sum() / max(lab[m].sum(), 1e-9))
    allm = np.ones(len(rows), bool)
    return dict(overall=f(allm), two_row=f(tw), mixed=f(mx))


def rule_k(rows):
    ks = {}
    for r in rows: ks[r["board"]] = ks.get(r["board"], 0) + int(r["rule"])
    return ks


def targets(rows, kind):
    y = np.array([float(r["label"]) for r in rows])
    if kind == "mm": return y, lambda p: p
    d = np.array([max(float(r["dist"]), 1.0) for r in rows])
    return y / d, lambda p: p * d  # share of pair length; back to mm by * dist


def make(name):
    kind, mdl = name.split("/")
    return kind, (Ridge(float(mdl[5:])) if mdl.startswith("ridge") else GBT())


def main():
    tr, dv = load(D / "pairs_train.csv"), load(D / "pairs_dev.csv")
    cats = cats_of(tr); Xtr, Xdv = feats(tr, cats), feats(dv, cats)
    boards = sorted({r["board"] for r in tr}); rng = np.random.RandomState(0); rng.shuffle(boards)
    fold = {b: i % 5 for i, b in enumerate(boards)}; f = np.array([fold[r["board"]] for r in tr])
    names = ["mm/ridge1", "mm/ridge30", "share/ridge1", "share/ridge30", "mm/gbt", "share/gbt"]
    cv = {}
    for nm in names:
        kind, _ = make(nm); sc = np.zeros(len(tr))
        for k in range(5):
            m = f == k; kind, mdl = make(nm); y, back = targets([r for r, a in zip(tr, m) if not a], kind)
            mdl.fit(Xtr[~m], y)
            _, back = targets([r for r, a in zip(tr, m) if a], kind); sc[m] = back(mdl.predict(Xtr[m]))
        pick = covered(tr, sc, rule_k(tr)); cv[nm] = shares(tr, pick)
    best = max(names, key=lambda n: cv[n]["overall"])
    kind, mdl = make(best); y, _ = targets(tr, kind); mdl.fit(Xtr, y)
    _, back = targets(dv, kind); sc = back(mdl.predict(Xdv))
    ks = rule_k(dv); pick = covered(dv, sc, ks)
    rule = np.array([bool(int(r["rule"])) for r in dv])
    # informational: rule extended to 2-wire part pairs = rule or adjacent (rank 1) at both ends with same/mirrored order
    ext = np.array([bool(int(r["rule"])) or (int(r["rank_a"]) == 1 and int(r["rank_b"]) == 1 and r["order_pair"] != "mixed") for r in dv])
    res = dict(cv_train=cv, best=best, dev_model=shares(dv, pick), dev_rule=shares(dv, rule), dev_rule_extended=shares(dv, ext),
               rule_rows=int(rule.sum()), ext_rows=int(ext.sum()), pairs_picked=int(pick.sum()))
    r_, m_ = res["dev_rule"], res["dev_model"]
    res["rel_gain"] = {k: m_[k] / r_[k] - 1 for k in r_}
    res["gate_pass"] = res["rel_gain"]["overall"] >= .10 and res["rel_gain"]["two_row"] >= .20 and res["rel_gain"]["mixed"] >= .20
    json.dump(res, open(D / "model_summary.json", "w"), indent=1)
    with open(D / "model_per_board.csv", "w") as fh:
        w = csv.writer(fh); w.writerow(["board", "k", "label_mm", "rule_mm", "model_mm"])
        lab = np.array([float(r["label"]) for r in dv])
        for b in sorted(ks):
            m = np.array([r["board"] == b for r in dv])
            w.writerow([b, ks[b], round(lab[m].sum(), 1), round(lab[m & rule].sum(), 1), round(lab[m & pick].sum(), 1)])
    print(json.dumps({k: res[k] for k in ("best", "dev_model", "dev_rule", "dev_rule_extended", "rel_gain", "gate_pass")}))
    print(json.dumps(cv))


if __name__ == "__main__":
    main()
