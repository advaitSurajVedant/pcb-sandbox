"""E184 s2 retrain: scripts/e184_train.py's training on the 167 e167 boards + the labelled boards in an extra rows dir (e184_launch.py
output); same held-out test (Aleste, PSLab, 120ch vs crossing count).
usage: e184_retrain.py [extra rows dir | none] [out json]   defaults runs/builder/e184/rows, runs/builder/e184/s2.json; prints <=20 lines."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import e167_data as D
import e167_train as T
root = D.root
F = ["len", "cross", "dens0", "pitch0", "edge0", "mask0", "tht0", "dens1", "pitch1", "edge1", "mask1", "tht1"]
BOARDS = {"Aleste": "pcbench__Aleste-520EX_aleste", "PSLab": "pcbench__kitspace_PSLab",
          "120ch": "pcbench__kitspace_120-channel-test-board"}


def ranks(v):
    v = np.asarray(v, float)
    if len(v) < 2:
        return np.zeros(len(v))
    o = np.argsort(v, kind="mergesort"); s = v[o]; r = np.empty(len(v)); i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[i]:
            j += 1
        r[o[i:j + 1]] = (i + j) / 2; i = j + 1
    return r / (len(v) - 1)


def rankmat(rows):
    return np.column_stack([ranks([float(r.get(k, 0) or 0) for r in rows]) for k in F])


def key(net, a, b):
    return (net,) + tuple(sorted([(round(a[0], 1), round(a[1], 1)), (round(b[0], 1), round(b[1], 1))]))


def held(name):
    ap = {r: json.load(open(root / f"runs/autopsy/fr-keepout@v40-e13-{r}/dev-v2-rs2/{name}.json")) for r in ("c1", "c2", "c3")}
    bi = D.A.parse_board(root / ap["c3"]["input"])
    seg = D.A.ratsnest(bi, max_pads=5000)
    cand = {key(bi["nets"][s[4]], s[:2], s[2:4]): (s[:2], s[2:4], bi["nets"][s[4]]) for s in seg}
    pos = set()
    for o in ap["c3"]["list"]:
        k = key(o["net"], o["a"], o["b"])
        cand.setdefault(k, (o["a"], o["b"], o["net"]))
        if o["class"] == "via":
            pos.add(k)
    keys = list(cand)
    segs = [[*cand[k][0], *cand[k][1], hash(cand[k][2]) & 0xffff] for k in keys]
    fe = D.feats(bi, segs, bi["bbox"])
    return fe, np.array([1 if k in pos else 0 for k in keys])


def rec(y, s, k):
    return float(y[np.argsort(-s, kind="mergesort")[:k]].sum() / max(1, y.sum()))


EXTRA = sys.argv[1] if len(sys.argv) > 1 else "runs/builder/e184/rows"
OUTP = sys.argv[2] if len(sys.argv) > 2 else "runs/builder/e184/s2.json"
rows = T.load_rows("runs/builder/e167/rows") + (T.load_rows(EXTRA) if EXTRA != "none" and Path(EXTRA).is_dir() else [])
y = np.array([1 if r["label"] == "open_via" else 0 for r in rows])
byb = {}
for i, r in enumerate(rows):
    byb.setdefault(r["board"], []).append(i)
X = np.zeros((len(rows), len(F)))
for b, ix in byb.items():
    X[ix] = rankmat([rows[i] for i in ix])
preds = {h: [T.fit_torch(X, y, h, s) for s in (0, 1, 2)] for h in (0, 16)}
out = {"train_boards": len(byb), "train_rows": len(rows), "train_pos": int(y.sum()), "features": F, "boards": {}}
tr_auc = float(np.nanmean([T.auc(y[ix], np.mean([p(X[ix]) for p in preds[16]], 0)) for ix in byb.values()]))
out["train_auc_insample"] = tr_auc
for nm, name in BOARDS.items():
    fe, yb = held(name)
    Xb = rankmat(fe)
    n = len(yb); cut = int(np.ceil(0.1 * n))
    base = T.baseline_score(fe)
    d = {"conns": n, "pos": int(yb.sum()), "base": {"auc": T.auc(yb, base), "r10": rec(yb, base, cut)}}
    for h, lab in ((16, "mlp"), (0, "logistic")):
        s = np.mean([p(Xb) for p in preds[h]], 0)
        d[lab] = {"auc": T.auc(yb, s), "r10": rec(yb, s, cut)}
    out["boards"][nm] = d
    print(nm, json.dumps(d))
Path(OUTP).parent.mkdir(parents=True, exist_ok=True)
Path(OUTP).write_text(json.dumps(out, indent=1))
print("train auc insample", tr_auc)
