"""E377: pair model with the 2-wire adjacent-pins rule (rule2) as feature and baseline. Same tables as E376.
Usage: uv run python router/learn/e377_pair_model.py   (writes runs/builder/e377/model_summary.json)"""
import csv, json, math, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import e376_pair_model as M

IN = Path("runs/builder/e376"); OUT = Path("runs/builder/e377")


def r2(r):
    return int(bool(int(r["rule"])) or (int(r["rank_a"]) == 1 and int(r["rank_b"]) == 1 and r["order_pair"] != "mixed"))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tr, dv = M.load(IN / "pairs_train.csv"), M.load(IN / "pairs_dev.csv")
    for rows in (tr, dv):
        for r in rows: r["rule2"] = r2(r)
    M.NUM = M.NUM + ["rule2"]
    cats = M.cats_of(tr)
    base_feats = M.feats
    def feats(rows, c):
        X = base_feats(rows, c)
        return np.c_[X, [float(r["rule2"]) * float(r["two_row_a"]) for r in rows]]
    Xtr, Xdv = feats(tr, cats), feats(dv, cats)
    kf = lambda rows: {b: sum(r["rule2"] for r in rows if r["board"] == b) for b in {r["board"] for r in rows}}
    boards = sorted({r["board"] for r in tr}); rng = np.random.RandomState(0); rng.shuffle(boards)
    fold = {b: i % 5 for i, b in enumerate(boards)}; f = np.array([fold[r["board"]] for r in tr])
    names = ["mm/ridge1", "mm/ridge30", "share/ridge1", "share/ridge30", "mm/gbt", "share/gbt"]
    cv = {}
    for nm in names:
        sc = np.zeros(len(tr))
        for k in range(5):
            m = f == k; kind, mdl = M.make(nm)
            y, _ = M.targets([r for r, a in zip(tr, m) if not a], kind); mdl.fit(Xtr[~m], y)
            _, back = M.targets([r for r, a in zip(tr, m) if a], kind); sc[m] = back(mdl.predict(Xtr[m]))
        cv[nm] = M.shares(tr, M.covered(tr, sc, kf(tr)))
    r2tr = np.array([bool(r["rule2"]) for r in tr]); cv["rule2"] = M.shares(tr, r2tr)
    best = max(names, key=lambda n: cv[n]["overall"])
    kind, mdl = M.make(best); y, _ = M.targets(tr, kind); mdl.fit(Xtr, y)
    _, back = M.targets(dv, kind); sc = back(mdl.predict(Xdv))
    ks = kf(dv); pick = M.covered(dv, sc, ks); rule2 = np.array([bool(r["rule2"]) for r in dv])
    res = dict(cv_train=cv, best=best, dev_model=M.shares(dv, pick), dev_rule2=M.shares(dv, rule2),
               rule2_rows=int(rule2.sum()), pairs_picked=int(pick.sum()),
               train_model=M.shares(tr, M.covered(tr, mdl.predict(Xtr) if kind == "mm" else mdl.predict(Xtr) * np.array([max(float(r["dist"]), 1.0) for r in tr]), kf(tr))))
    a, b = res["dev_rule2"], res["dev_model"]
    res["rel_gain"] = {k: b[k] / a[k] - 1 for k in a}
    res["gate_pass"] = res["rel_gain"]["overall"] >= .10 and res["rel_gain"]["two_row"] >= 0 and res["rel_gain"]["mixed"] >= 0
    json.dump(res, open(OUT / "model_summary.json", "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("best", "train_model", "dev_model", "dev_rule2", "rel_gain", "gate_pass")}))


if __name__ == "__main__":
    main()
