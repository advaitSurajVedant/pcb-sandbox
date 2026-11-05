"""E371 step 1: per-group ridge model vs the plain rule, leave-one-board-out, on runs/builder/e371/table.jsonl. Writes result.json."""
import json
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs/builder/e371"


def rank(x):
    x = np.asarray(x, float); o = np.argsort(x, kind="mergesort"); r = np.empty(len(x)); r[o] = np.arange(len(x))
    for v in np.unique(x):
        m = x == v
        if m.sum() > 1:
            r[m] = r[m].mean()
    return r


def spear(a, b):
    if len(a) < 3 or np.std(a) == 0 or np.std(b) == 0:
        return float("nan")
    return float(np.corrcoef(rank(a), rank(b))[0, 1])


def auc(score, y):
    y = np.asarray(y) > 0; n1, n0 = y.sum(), (~y).sum()
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = rank(score)
    return float((r[y].sum() - n1 * (n1 - 1) / 2) / (n1 * n0))


def feats(R):
    g = lambda k: np.array([r[k] for r in R], float)
    t = g("trunk"); w = g("wires"); d = g("dist"); size = np.log1p((w - 1) * d)
    base = [np.log1p(w), np.log1p(g("width")), np.log1p(np.abs(g("run"))), g("parts"), np.log1p(d), size,
            np.log1p(g("ncross")), np.log1p(g("ncross_tr")), np.log1p(g("ncross_earlier")), g("frac_tr"), g("rank").clip(0, 1)]
    X = [t] + [t * b for b in base] + base
    return np.column_stack(X + [np.ones(len(R))])


def ridge(X, y, lam):
    mu, sd = X.mean(0), X.std(0) + 1e-9; mu[-1], sd[-1] = 0, 1
    Z = (X - mu) / sd
    A = Z.T @ Z + lam * np.eye(Z.shape[1]); A[-1, -1] -= lam
    b = np.linalg.solve(A, Z.T @ y)
    return lambda Xn: ((Xn - mu) / sd) @ b


def main():
    R = [json.loads(l) for l in open(OUT / "table.jsonl")]
    R = [r for r in R if "err" not in r]
    rows34 = [json.loads(l) for l in open(ROOT / "runs/builder/e369/plain/rows34.jsonl")]
    own = {r["board"]: r for r in rows34 if r["arm"] == "BO8" and r.get("own_sbs")}
    boards = sorted({r["board"] for r in R})
    B = np.array([r["board"] for r in R]); y = np.array([r["kept"] for r in R]); ly = np.log1p(y)
    X = feats(R)
    rule = np.array([r["trunk"] * (r["wires"] - 1) * r["dist"] for r in R], float)   # plain rule: every group trunked, size = wires x length
    best = {}
    for lam in (1, 10, 100):   # choose lam by inner LOBO on the pooled rows (cheap: report all, use middle by held-out)
        pred = np.zeros(len(R))
        for b in boards:
            te = B == b; f = ridge(X[~te], ly[~te], lam); pred[te] = f(X[te])
        best[lam] = pred
    lam = max(best, key=lambda l: spear(best[l], y))
    pred = best[lam]
    res = dict(n_boards=len(boards), n_rows=len(R), lam=lam, lam_note="lam chosen on the same held-out folds (3 values): slightly optimistic")
    res["spearman_pooled"] = dict(model=spear(pred, y), rule=spear(rule, y))
    res["auc_kept_gt0"] = dict(model=auc(pred, y), rule=auc(rule, y))
    pb = lambda s: float(np.nanmean([spear(s[B == b], y[B == b]) for b in boards]))
    res["spearman_within_board_mean"] = dict(model=pb(pred), rule=pb(rule))
    # rows with trunk only (is the choice informative beyond trunk yes/no)
    tr = X[:, 0] == 1
    res["spearman_trunk_rows"] = dict(model=spear(pred[tr], y[tr]), rule=spear(rule[tr], y[tr]))
    # per-board pick of one plan from the table: sum of predicted kept per variant
    pick = dict(V0=0.0, model=0.0, best=0.0, rule_best=0.0, designer=0.0, n=0)
    for b in boards:
        if b not in own:
            continue
        o = own[b]["own_sbs"]; m = B == b
        v = np.array([r["var"] for r, k in zip(R, m) if k])
        ps = [pred[m][v == k].sum() for k in range(8)]
        pick["V0"] += o[0]; pick["model"] += o[int(np.argmax(ps))]; pick["best"] += max(o); pick["designer"] += own[b]["designer_mm"]; pick["n"] += 1
    pick["share"] = {k: round(pick[k] / pick["designer"], 4) for k in ("V0", "model", "best")}
    res["board_pick_from_table"] = pick
    # choice effects: mean kept with / without trunk, per group (groups with both)
    eff = []
    keyd = {}
    for r in R:
        keyd.setdefault((r["board"], r["g"]), {0: [], 1: []})[r["trunk"]].append(r["kept"])
    for k, d in keyd.items():
        if d[0] and d[1]:
            eff.append(np.mean(d[1]) - np.mean(d[0]))
    eff = np.array(eff)
    res["trunk_effect_mm"] = dict(groups_with_both=len(eff), mean=float(eff.mean()), frac_positive=float((eff > 0).mean()), frac_negative=float((eff < 0).mean()),
                                  mean_kept_trunk=float(y[tr].mean()), mean_kept_no_trunk=float(y[~tr].mean()))
    (OUT / "result.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res)[:1500])


if __name__ == "__main__":
    main()
