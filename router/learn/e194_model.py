"""E194 s2: via-need model check on 3-repeat labels.
usage: uv run python router/learn/e194_model.py [--out runs/builder/e194/model_check_partial.json]
Boards used: those with .sum.json in all of r1, r2, r3 (rows in runs/builder/e194/r*/rows).
Label per connection = share of the 3 repeats that ended open with cause via (row label open_via);
positive (for AUC / recall) = share >= 2/3; the model trains on the soft share (BCE).
Features = E167's, with len and cross as per-board percentile ranks and board_conns dropped.
Baselines: crossing count; E167 one-run model (trained on runs/builder/e167/rows, boards of the held fold removed).
Targets (test only): PSLab, 120-channel, Aleste from the Referee's v40 e14 c1 autopsies; label = via open in that run.
Rerun on all 40: same command once the data job ends. Light: 1 thread, no Freerouting."""
import argparse, glob, json, os, sys
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "scripts"))
sys.path.insert(0, str(root))
import torch
torch.set_num_threads(1)
import e167_train as T

E194 = root / "runs/builder/e194"
BASE = [f for f in T.FEATS if f not in ("len", "cross", "board_conns")]
TARGETS = {"PSLab": "pcbench__kitspace_PSLab", "120ch": "pcbench__kitspace_120-channel-test-board",
           "Aleste": "pcbench__Aleste-520EX_aleste"}


def key(net, a, b):
    p = sorted([(round(a[0], 1), round(a[1], 1)), (round(b[0], 1), round(b[1], 1))])
    return (net, tuple(p[0]), tuple(p[1]))


def pct_rank(v):
    v = np.asarray(v, float)
    if len(v) < 2:
        return np.zeros(len(v))
    order = np.argsort(np.argsort(v, kind="mergesort"), kind="mergesort")
    return order / (len(v) - 1)


def feats(rows):
    """E194 features: E167 ones minus len/cross/board_conns, plus per-board ranks of len and cross."""
    X = T.feature_matrix(rows)
    cols = [X[:, T.FEATS.index(k)] for k in BASE]
    bd = np.array([hash(r.get("board", "")) for r in rows])
    rl, rc = np.zeros(len(rows)), np.zeros(len(rows))
    for b in set(bd):
        m = bd == b
        rl[m] = pct_rank([rows[i]["len"] for i in np.where(m)[0]])
        rc[m] = pct_rank([rows[i].get("cross", 0) for i in np.where(m)[0]])
    return np.column_stack(cols + [rl, rc])


def load_merged():
    boards = [Path(p).name[:-9] for p in sorted(glob.glob(str(E194 / "r1/rows/*.sum.json")))]
    boards = [b for b in boards if all((E194 / f"r{i}/rows/{b}.sum.json").exists() for i in (1, 2, 3))]
    rows, share = [], []
    for b in boards:
        per = []
        for i in (1, 2, 3):
            d = {}
            for ln in open(E194 / f"r{i}/rows/{b}.jsonl"):
                if ln.strip():
                    r = json.loads(ln)
                    d[key(r["net"], r["a"], r["b"])] = r
            per.append(d)
        for k in per[0]:
            rs = [d[k] for d in per if k in d]
            rows.append(rs[0])
            share.append(sum(r["label"] == "open_via" for r in rs) / 3.0)
    return boards, rows, np.array(share)


def metrics(y, s, nconn):
    return {"auc": T.auc(y, s), "recall50": None if y.sum() == 0 else float(y[np.argsort(-s, kind="mergesort")[:50]].sum() / y.sum())}


def mean_of(ms, k):
    v = [m[k] for m in ms if m[k] is not None and m[k] == m[k]]
    return round(float(np.mean(v)), 3) if v else None


def fit(X, y, seeds=(0, 1, 2)):
    ps = [T.fit_torch(X, y, 16, s) for s in seeds]
    return lambda Z: np.mean([p(Z) for p in ps], axis=0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(E194 / "model_check_partial.json"))
    a = ap.parse_args()
    boards, rows, share = load_merged()
    X = feats(rows)
    ypos = (share >= 2 / 3 - 1e-9).astype(int)
    bnames = np.array([r["board"] for r in rows])
    old = T.load_rows(str(root / "runs/builder/e167/rows"))
    Xo, yo = T.feature_matrix(old), np.array([1 if r["label"] == "open_via" else 0 for r in old])
    ob = np.array([r["board"] for r in old])
    out = {"boards": len(boards), "connections": len(rows), "positives": int(ypos.sum()), "folds": [], "status": "partial, informational"}
    mf = {"e194": [], "e167": [], "cross": []}
    for held in T.board_folds(list(bnames), 4):
        te = np.array([b in held for b in bnames])
        if ypos[te].sum() == 0 or ypos[~te].sum() == 0:
            continue
        s94 = fit(X[~te], share[~te])(X[te])
        tro = ~np.isin(ob, list(held))
        s67 = fit(Xo[tro], yo[tro])(T.feature_matrix([r for r, t in zip(rows, te) if t]))
        sc = T.baseline_score([r for r, t in zip(rows, te) if t])
        f = {"boards": len(held), "pos": int(ypos[te].sum())}
        for nm, s in (("e194", s94), ("e167", s67), ("cross", sc)):
            f[nm] = metrics(ypos[te], s, 0)
            mf[nm].append(f[nm])
        out["folds"].append(f)
    out["fold_mean"] = {k: {"auc": mean_of(v, "auc"), "recall50": mean_of(v, "recall50")} for k, v in mf.items()}
    # targets: train on all merged rows (E194) / all E167 rows (E167)
    p94, p67 = fit(X, share), fit(Xo, yo)
    sys.path.insert(0, str(root / "scripts"))
    import e167_data as D
    out["targets"] = {}
    for short, name in TARGETS.items():
        f = root / f"runs/autopsy/fr-keepout@v40-e14-c1/dev-v2-rs2/{name}.json"
        if not f.exists():
            continue
        apj = json.load(open(f))
        bi = D.A.parse_board(root / apj["input"])
        seg = D.A.ratsnest(bi, max_pads=5000)
        cand = {key(bi["nets"][s[4]], s[:2], s[2:4]): (s[:2], s[2:4], bi["nets"][s[4]]) for s in seg}
        vias = set()
        for o in apj["list"]:
            k = key(o["net"], o["a"], o["b"])
            cand.setdefault(k, (o["a"], o["b"], o["net"]))
            if o["class"] == "via":
                vias.add(k)
        keys = list(cand)
        segs = [[*cand[k][0], *cand[k][1], hash(cand[k][2]) & 0xffff] for k in keys]
        fe = D.feats(bi, segs, bi["bbox"])
        for r, k in zip(fe, keys):
            r.update(layers=len(bi["layers"]), board_conns=len(seg), board=short)
        y = np.array([1 if k in vias else 0 for k in keys])
        res = {"conns": len(keys), "pos": int(y.sum())}
        for nm, s in (("e194", p94(feats(fe))), ("e167", p67(T.feature_matrix(fe))), ("cross", T.baseline_score(fe))):
            res[nm] = metrics(y, s, len(keys))
        out["targets"][short] = res
    Path(a.out).write_text(json.dumps(out, indent=1))
    print(f"boards {out['boards']} conns {out['connections']} pos {out['positives']} (partial, informational)")
    for k, v in out["fold_mean"].items():
        print("folds", k, v)
    for t, v in out["targets"].items():
        print(t, v["conns"], "pos", v["pos"], *[f"{n} auc {v[n]['auc']:.2f} r50 {v[n]['recall50']}" for n in ("e194", "e167", "cross")])


if __name__ == "__main__":
    main()
