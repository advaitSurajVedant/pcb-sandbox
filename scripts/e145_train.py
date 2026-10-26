"""E145 step 2: logistic + small MLP on runs/builder/e145/table.jsonl (train boards), scored on eval boards. Writes s2.json."""
import json, math
from pathlib import Path
import numpy as np, torch
OUT = Path("runs/builder/e145"); torch.manual_seed(0); np.random.seed(0)
rows = [json.loads(l) for l in open(OUT / "table.jsonl")]
FEATS = ["log_pads", "frac_top", "frac_bottom", "th_share", "span", "bbox_w", "bbox_h", "in_bundle", "bundle_size",
         "order_one_layer", "cs_top", "cs_bottom", "crossings", "cr_missing", "layers", "board_conns"]  # none from designer copper
def fx(r):
    n = r["pads"]; cr = r["crossings"] or 0
    return [math.log(n), r["pads_top"] / n, r["pads_bottom"] / n, r["th_share"], math.log1p(r["span_mm"]), math.log1p(r["bbox_w"]),
            math.log1p(r["bbox_h"]), float(r["in_bundle"]), math.log1p(r["bundle_size"]), float(r["order_one_layer"]),
            float("top" in r["common_side"]), float("bottom" in r["common_side"]), math.log1p(cr), float(r["crossings"] is None),
            r["layers"] / 4, math.log(max(r["board_conns"], 1))]
X = np.array([fx(r) for r in rows], dtype=np.float32); y = np.array([r["label_one_layer"] for r in rows], dtype=np.float32)
tr = np.array([r["split"] == "train" for r in rows]); ev = ~tr
mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-6; Xn = ((X - mu) / sd).astype(np.float32)
def bal(yt, p):
    tp = ((yt == 1) & (p == 1)).sum(); fn = ((yt == 1) & (p == 0)).sum(); tn = ((yt == 0) & (p == 0)).sum(); fp = ((yt == 0) & (p == 1)).sum()
    return round(float((tp / max(tp + fn, 1) + tn / max(tn + fp, 1)) / 2), 4)
def fit(model, Xt, yt, ep=60, lr=0.01, wd=1e-4):
    opt = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=wd)
    pw = torch.tensor(float((1 - yt.mean()) / yt.mean()))
    Xt = torch.tensor(Xt); yt = torch.tensor(yt)
    for e in range(ep):
        perm = torch.randperm(len(Xt))
        for i in range(0, len(Xt), 512):
            b = perm[i:i + 512]
            loss = torch.nn.functional.binary_cross_entropy_with_logits(model(Xt[b]).squeeze(1), yt[b], pos_weight=pw)
            opt.zero_grad(); loss.backward(); opt.step()
    return model
def prob(m, Xa):
    with torch.no_grad(): return torch.sigmoid(m(torch.tensor(Xa)).squeeze(1)).numpy()
res = {"features": FEATS, "n_train": int(tr.sum()), "n_eval": int(ev.sum()), "models": {}}
d = Xn.shape[1]
models = {"logistic": torch.nn.Linear(d, 1),
          "mlp": torch.nn.Sequential(torch.nn.Linear(d, 32), torch.nn.ReLU(), torch.nn.Linear(32, 16), torch.nn.ReLU(), torch.nn.Linear(16, 1))}
band = lambda r: "<=40" if r["board_conns"] <= 40 else "41-150" if r["board_conns"] <= 150 else ">150"
bands = np.array([band(r) for r in rows]); BN = ("<=40", "41-150", ">150")
fitted = {}
for k, m in models.items():
    fit(m, Xn[tr], y[tr], ep=40 if k == "logistic" else 60); fitted[k] = m
    pr = (prob(m, Xn) > 0.5).astype(int)
    res["models"][k] = {"train_bal": bal(y[tr], pr[tr]), "eval_bal": bal(y[ev], pr[ev]),
                        "eval_bands": {b: bal(y[ev & (bands == b)], pr[ev & (bands == b)]) for b in BN},
                        "eval_pred_yes": int(pr[ev].sum())}
    if k == "logistic":
        w = m.weight.detach().numpy()[0]
        res["models"][k]["top_weights"] = sorted(((f, round(float(v), 2)) for f, v in zip(FEATS, w)), key=lambda t: -abs(t[1]))[:6]
best = max(res["models"], key=lambda k: res["models"][k]["eval_bal"]); res["best"] = best
base = res["models"][best]["eval_bal"]; imp = {}
for j, f in enumerate(FEATS):
    Xp = Xn.copy(); Xp[ev, j] = np.random.permutation(Xp[ev, j])
    imp[f] = round(base - bal(y[ev], (prob(fitted[best], Xp) > 0.5).astype(int)[ev]), 4)
res["perm_importance_drop"] = dict(sorted(imp.items(), key=lambda t: -t[1])[:6])
res["band_rows_eval"] = {b: int((ev & (bands == b)).sum()) for b in BN}
cs = np.array([bool(r["common_side"]) for r in rows]).astype(int)
res["rule_all_pads_one_side_eval_bands"] = {b: bal(y[ev & (bands == b)], cs[ev & (bands == b)]) for b in BN}
sel = np.array([r["label_one_layer"] and r["label_main"] in ("top", "bottom") for r in rows])
yl = np.array([r["label_main"] == "top" for r in rows], dtype=np.float32)
ml = torch.nn.Linear(d, 1); opt = torch.optim.Adam(ml.parameters(), lr=0.01)
Xt = torch.tensor(Xn[tr & sel]); yt = torch.tensor(yl[tr & sel])
for e in range(200):
    loss = torch.nn.functional.binary_cross_entropy_with_logits(ml(Xt).squeeze(1), yt); opt.zero_grad(); loss.backward(); opt.step()
pl = prob(ml, Xn) > 0.5
pick = np.array([r["pads_top"] >= r["pads_bottom"] for r in rows])
e1 = ev & sel
res["layer_pick"] = {"n_eval_one_layer": int(e1.sum()), "model_acc": round(float((pl[e1] == yl[e1].astype(bool)).mean()), 4),
                     "side_most_pads_acc": round(float((pick[e1] == yl[e1].astype(bool)).mean()), 4), "always_top": round(float(yl[e1].mean()), 4)}
lg = fitted["logistic"]
json.dump({"mu": mu.tolist(), "sd": sd.tolist(), "w": lg.weight.detach().numpy()[0].tolist(), "b": float(lg.bias.detach()),
           "pick_w": ml.weight.detach().numpy()[0].tolist(), "pick_b": float(ml.bias.detach()), "feats": FEATS}, open(OUT / "model_logistic.json", "w"))
res["pass_bar_0.668"] = bool(base >= 0.668)
Path(OUT / "s2.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res)[:2500])
