"""E372 step 3: ridge per-group model trained on training rows (runs/builder/e372/rows.jsonl), tested on the 27 dev lay boards (E371 table); vs plain rule."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from e371_group_model import feats, ridge, spear, auc
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs/builder/e372"


def load(p):
    return [r for r in (json.loads(l) for l in open(p)) if "err" not in r]


def main():
    T = load(OUT / "rows.jsonl")
    byb = {}
    for r in T:
        byb.setdefault(r["board"], []).append(r)
    drop = [b for b, v in byb.items() if all(x.get("run", 0) == 0 for x in v) or not any(x["kept"] > 0 for x in v)]
    T = [r for r in T if r["board"] not in drop]
    D = load(ROOT / "runs/builder/e371/table.jsonl")
    rows34 = [json.loads(l) for l in open(ROOT / "runs/builder/e369/plain/rows34.jsonl")]
    own = {r["board"]: r for r in rows34 if r["arm"] == "BO8" and r.get("own_sbs")}
    Xt, yt = feats(T), np.log1p([r["kept"] for r in T])
    Bt = np.array([r["board"] for r in T]); tb = sorted(set(Bt))
    Xd, yd = feats(D), np.array([r["kept"] for r in D]); Bd = np.array([r["board"] for r in D])
    rule = lambda R: np.array([r["trunk"] * (r["wires"] - 1) * r["dist"] for r in R], float)
    res = dict(n_train_boards=len(tb), n_train_rows=len(T), dropped_boards=len(drop), n_dev_boards=len(set(Bd)), n_dev_rows=len(D))
    rng = np.random.RandomState(0); fold = {b: i % 5 for i, b in enumerate(rng.permutation(tb))}
    F = np.array([fold[b] for b in Bt]); cv = {}
    for lam in (1, 10, 100, 1000):
        p = np.zeros(len(T))
        for k in range(5):
            te = F == k; p[te] = ridge(Xt[~te], yt[~te], lam)(Xt[te])
        cv[lam] = spear(p, np.expm1(yt))
    lam = max(cv, key=cv.get); res["lam"] = lam; res["train_cv_spearman"] = cv
    res["train_cv_rule_spearman"] = spear(rule(T), np.expm1(yt))
    f = ridge(Xt, yt, lam); pd = f(Xd)
    res["dev_spearman_pooled"] = dict(model=spear(pd, yd), rule=spear(rule(D), yd))
    res["dev_auc"] = dict(model=auc(pd, yd), rule=auc(rule(D), yd))
    pb = lambda s: float(np.nanmean([spear(s[Bd == b], yd[Bd == b]) for b in set(Bd)]))
    res["dev_within_board"] = dict(model=pb(pd), rule=pb(rule(D)))
    pick = dict(V0=0.0, model=0.0, best=0.0, designer=0.0, n=0)
    for b in sorted(set(Bd)):
        if b not in own:
            continue
        o = own[b]["own_sbs"]; m = Bd == b
        v = np.array([r["var"] for r, k in zip(D, m) if k])
        ps = [pd[m][v == k].sum() for k in range(8)]
        pick["V0"] += o[0]; pick["model"] += o[int(np.argmax(ps))]; pick["best"] += max(o); pick["designer"] += own[b]["designer_mm"]; pick["n"] += 1
    pick["share"] = {k: round(pick[k] / pick["designer"], 4) for k in ("V0", "model", "best")}
    g = pick["share"]; pick["gain_kept"] = round((g["model"] - g["V0"]) / (g["best"] - g["V0"]), 3)
    res["dev_pick"] = pick
    (OUT / "result.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res))


main()
