"""E370: predict which of 8 bus-plan variants keeps most side-by-side mm, from the starting board only.
Rows: e369 plain rows34 (BO8 own_sbs) + e365 step-1 rows (V0..V7). Leave-one-board-out. Informational."""
import json, random, itertools, sys
import numpy as np

ROOT = "runs/builder/"
K = 8


def fr_of(k):
    return 1.0 if k == 0 else random.Random(k).uniform(0.5, 1.0)


def load():
    B = {}  # board -> dict(des, y[8], wires, groups)
    rows = [json.loads(l) for l in open(ROOT + "e369/plain/rows34.jsonl")]
    v0 = {r["board"]: r for r in rows if r["arm"] == "V0" and r["status"] == "ok"}
    for r in rows:
        if r["arm"] == "BO8" and r["status"] == "ok" and r.get("own_sbs") and r["designer_mm"] > 0:
            w = v0.get(r["board"], r)
            B[r["board"]] = dict(des=r["designer_mm"], y=np.array([0.0 if v is None else v for v in r["own_sbs"][:K]]), wires=r["wires"],
                                 groups=r["groups_laid"], src="e369")
    e = {}
    for l in open(ROOT + "e365/rows.jsonl"):
        r = json.loads(l)
        if r["status"] == "ok" and r["designer_mm"] > 0 and int(r["arm"][1:]) < K:
            e.setdefault(r["board"], {})[int(r["arm"][1:])] = r
    for b, d in e.items():
        if len(d) == K and b not in B:
            B[b] = dict(des=d[0]["designer_mm"], y=np.array([d[k]["kept_mm"] for k in range(K)]),
                        wires=d[0]["wires"], groups=d[0]["groups"], src="e365")
    return B


def feats(b, k):
    fr = fr_of(k); w = np.log1p(b["wires"]); g = np.log1p(b["groups"])
    oh = [1.0 * (k == j) for j in range(1, K)]
    return np.array([1.0, fr, k == 0, w * fr, g * fr, w * (k == 0), g * (k == 0)] + oh
                    + [o * w for o in oh] + [o * g for o in oh], float)


class Tree:
    """tiny greedy regression tree (numpy; sklearn is not a dependency)."""
    def __init__(self, max_depth=3, min_samples_leaf=5):
        self.d, self.m = max_depth, min_samples_leaf

    def _fit(self, X, Y, d):
        if d == 0 or len(Y) < 2 * self.m:
            return float(Y.mean())
        best = None
        for j in range(1, X.shape[1]):
            for t in np.unique(X[:, j])[:-1]:
                L = X[:, j] <= t
                if L.sum() < self.m or (~L).sum() < self.m:
                    continue
                e = ((Y[L] - Y[L].mean()) ** 2).sum() + ((Y[~L] - Y[~L].mean()) ** 2).sum()
                if best is None or e < best[0]:
                    best = (e, j, t, L)
        if best is None:
            return float(Y.mean())
        _, j, t, L = best
        return (j, t, self._fit(X[L], Y[L], d - 1), self._fit(X[~L], Y[~L], d - 1))

    def fit(self, X, Y):
        self.t = self._fit(X, Y, self.d); return self

    def _p(self, n, x):
        while isinstance(n, tuple):
            n = n[2] if x[n[0]] <= n[1] else n[3]
        return n

    def predict(self, X):
        return np.array([self._p(self.t, x) for x in X])


def share_pair(b, pair):
    return max(b["y"][list(pair)]) / b["des"]


def main():
    B = load(); names = sorted(B); n = len(names)
    print("n boards", n, {s: sum(B[x]["src"] == s for x in names) for s in ("e369", "e365")})
    D = sum(B[x]["des"] for x in names)
    pooled = lambda f: sum(f(B[x]) * B[x]["des"] for x in names) / D
    sh = {}
    sh["default"] = pooled(lambda b: b["y"][0] / b["des"])
    sh["best_of_8"] = pooled(lambda b: b["y"].max() / b["des"])
    arms = {"fixed_pair": [], "ridge2": [], "tree2": []}
    DecisionTreeRegressor = Tree
    got = {a: 0.0 for a in arms}; picks = {}
    for t in names:
        tr = [x for x in names if x != t]; b = B[t]
        pairs = list(itertools.combinations(range(K), 2))
        bp = max(pairs, key=lambda p: sum(share_pair(B[x], p) * B[x]["des"] for x in tr))
        got["fixed_pair"] += share_pair(b, bp) * b["des"]; picks[t] = bp
        X = np.array([feats(B[x], k) for x in tr for k in range(K)])
        Y = np.array([B[x]["y"][k] / B[x]["des"] for x in tr for k in range(K)])
        # label relative to the board's default share so boards with low totals do not dominate
        Y = Y - np.repeat([B[x]["y"][0] / B[x]["des"] for x in tr], K)
        lam = 1.0
        w = np.linalg.solve(X.T @ X + lam * np.eye(X.shape[1]), X.T @ Y)
        Xt = np.array([feats(b, k) for k in range(K)])
        top = np.argsort(-(Xt @ w))[:2]
        got["ridge2"] += share_pair(b, top) * b["des"]
        if DecisionTreeRegressor:
            m = DecisionTreeRegressor(max_depth=3, min_samples_leaf=5).fit(X, Y)
            top = np.argsort(-m.predict(Xt))[:2]
            got["tree2"] += share_pair(b, top) * b["des"]
    gain = sh["best_of_8"] - sh["default"]
    out = dict(n=n, default=round(sh["default"], 4), best_of_8=round(sh["best_of_8"], 4))
    for a in arms:
        s = got[a] / D
        out[a] = dict(share=round(s, 4), recovers=round((s - sh["default"]) / gain, 3) if gain > 0 else None)
    out["pass"] = {a: bool(out[a]["recovers"] is not None and out[a]["recovers"] >= 0.6
                           and out[a]["share"] - out["fixed_pair"]["share"] >= 0.01)
                   for a in ("ridge2", "tree2")}
    out["note"] = "board feats: log wires, log groups only (no layer/pin/area); variants = random seeds"
    import os
    os.makedirs(ROOT + "e370", exist_ok=True)
    json.dump(dict(out, per_board_fixed_pair={k: list(map(int, v)) for k, v in picks.items()}),
              open(ROOT + "e370/result.json", "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
