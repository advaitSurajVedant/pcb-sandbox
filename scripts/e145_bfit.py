"""E145 step 5: learned side-by-side bundle finder (logistic + small MLP) on btable.jsonl; baselines; E145 re-run with the learned
flag; counts on the 10 unclean Router v40 boards. Writes runs/builder/e145/bundle_finder.json."""
import json, math
from pathlib import Path
import numpy as np, torch
OUT = Path("runs/builder/e145"); torch.manual_seed(0); np.random.seed(0)
split = json.load(open("runs/builder/e076/splits.json"))
part = {b: ("train" if k == "train" else "eval") for k in ("train", "val", "test") for b in split[k]}
rows = [json.loads(l) for l in open(OUT / "btable.jsonl")]
rows = [r for r in rows if r["label"] is not None and not r["plane"]]
dev = [json.loads(l) for l in open(OUT / "btable_dev.jsonl")]
FE = ["n", "tot_pair", "kept_frac", "in_keep", "rank_disp", "pitch_a", "pitch_b", "pitch_ratio", "len", "ext_a", "ext_b", "ext_ratio",
      "ext_over_len", "dens_a", "dens_b", "pads", "pads_top", "pads_bot", "th", "gtop", "gbot", "through", "cross", "cross_missing",
      "layers", "conns", "old", "new", "same_side_ordered"]


def fx(r):
    cr = r["cross"] or 0.0
    return [math.log(r["n"]), math.log(r["tot_pair"]), r["kept_frac"], float(r["in_keep"]), r["rank_disp"], math.log1p(r["pitch_a"]),
            math.log1p(r["pitch_b"]), r["pitch_ratio"], math.log1p(r["len"]), math.log1p(r["ext_a"]), math.log1p(r["ext_b"]),
            r["ext_ratio"], math.log1p(r["ext_over_len"]), min(r["dens_a"], 3), min(r["dens_b"], 3), math.log(r["pads"]),
            r["pads_top"], r["pads_bot"], r["th"], float(r["gtop"]), float(r["gbot"]), float(r["through"]), math.log1p(cr),
            float(r["cross"] is None), r["layers"] / 4, math.log(max(r["conns"], 1)), float(r["old"]), float(r["new"]),
            float(r["in_keep"] and (r["gtop"] or r["gbot"]))]


X = np.array([fx(r) for r in rows], dtype=np.float32); y = np.array([r["label"] for r in rows], dtype=np.float32)
tr = np.array([part[r["board"]] == "train" for r in rows]); ev = ~tr
boards = np.array([r["board"] for r in rows])
mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-6
Xn = ((X - mu) / sd).astype(np.float32)
d = X.shape[1]


def mk(kind):
    if kind == "logistic":
        return torch.nn.Linear(d, 1)
    return torch.nn.Sequential(torch.nn.Linear(d, 32), torch.nn.ReLU(), torch.nn.Linear(32, 16), torch.nn.ReLU(), torch.nn.Linear(16, 1))


def fit(kind, Xt, yt):
    m = mk(kind); ep = 40 if kind == "logistic" else 60
    opt = torch.optim.Adam(m.parameters(), lr=0.01, weight_decay=1e-4)
    pw = torch.tensor(float((1 - yt.mean()) / max(yt.mean(), 1e-3)))
    Xt = torch.tensor(Xt); yt = torch.tensor(yt)
    for e in range(ep):
        perm = torch.randperm(len(Xt))
        for i in range(0, len(Xt), 512):
            b = perm[i:i + 512]
            loss = torch.nn.functional.binary_cross_entropy_with_logits(m(Xt[b]).squeeze(1), yt[b], pos_weight=pw)
            opt.zero_grad(); loss.backward(); opt.step()
    return m


def prob(m, Xa):
    with torch.no_grad():
        return torch.sigmoid(m(torch.tensor(Xa)).squeeze(1)).numpy()


def prec_at_recall(yt, s, rec=0.55):
    if yt.sum() == 0:
        return None, None
    o = np.argsort(-s); ys = yt[o]; tp = np.cumsum(ys); k = int(np.searchsorted(tp, rec * yt.sum())) + 1
    k = min(k, len(ys))
    return round(float(tp[k - 1] / k), 4), float(s[o][k - 1])


def ap(yt, s):
    if yt.sum() == 0:
        return None
    o = np.argsort(-s); ys = yt[o]; tp = np.cumsum(ys); prec = tp / (np.arange(len(ys)) + 1)
    return round(float((prec * ys).sum() / ys.sum()), 4)


def pr_binary(yt, p):
    tp = float(((yt == 1) & (p == 1)).sum()); pp = float(p.sum())
    return {"precision": round(tp / max(pp, 1), 4), "recall": round(tp / max(yt.sum(), 1), 4), "predicted": int(pp)}


conns = np.array([r["conns"] for r in rows])
band = np.where(conns <= 40, "<=40", np.where(conns <= 150, "41-150", ">150"))
BN = ("<=40", "41-150", ">150")


def summ(s, mask, thr=None):
    out = {}
    p, t = prec_at_recall(y[mask], s[mask]); out["prec_at_recall_0.55"] = p; out["ap"] = ap(y[mask], s[mask])
    out["base_rate"] = round(float(y[mask].mean()), 4)
    out["bands"] = {}
    for b in BN:
        m = mask & (band == b)
        if y[m].sum() > 0:
            out["bands"][b] = {"prec_at_recall_0.55": prec_at_recall(y[m], s[m])[0], "ap": ap(y[m], s[m]), "n": int(m.sum()), "pos": int(y[m].sum())}
    return out, t


res = {"features": FE, "rows": {"train": int(tr.sum()), "eval": int(ev.sum())}, "boards": {"train": len(set(boards[tr])), "eval": len(set(boards[ev]))},
       "pos": {"train": int(y[tr].sum()), "eval": int(y[ev].sum())}, "baselines": {}, "models": {}}
# baselines
cols = {"old_order_test": [r["old"] for r in rows], "net_level_finder": [r["new"] for r in rows],
        "same_parts_in_order_one_outer_layer": [bool(r["in_keep"] and (r["gtop"] or r["gbot"])) for r in rows]}
for k, v in cols.items():
    v = np.array(v).astype(int)
    res["baselines"][k] = {"train": pr_binary(y[tr], v[tr]), "eval": pr_binary(y[ev], v[ev]),
                           "eval_bands": {b: pr_binary(y[ev & (band == b)], v[ev & (band == b)]) for b in BN}}
# models; out-of-fold scores on train, chosen by train cross-validation AP
fold = {b: i % 5 for i, b in enumerate(sorted(set(boards[tr])))}
fid = np.array([fold.get(b, -1) for b in boards])
oof = {}; full = {}; thr = {}
for kind in ("logistic", "mlp"):
    s_oof = np.zeros(len(rows), dtype=np.float32)
    for f in range(5):
        m = fit(kind, Xn[tr & (fid != f)], y[tr & (fid != f)]); sel = tr & (fid == f); s_oof[sel] = prob(m, Xn[sel])
    m = fit(kind, Xn[tr], y[tr]); s = prob(m, Xn); s[tr] = s_oof[tr]
    oof[kind] = s_oof; full[kind] = (m, s)
    st, t_tr = summ(s, tr); se, _ = summ(s, ev)
    p_ev_at_train_thr = pr_binary(y[ev], (s[ev] >= t_tr).astype(int))
    res["models"][kind] = {"train_cv": st, "heldout": se, "train_recall_0.55_threshold": round(t_tr, 4),
                           "heldout_at_train_threshold": p_ev_at_train_thr}
    thr[kind] = t_tr
best = max(res["models"], key=lambda k: res["models"][k]["train_cv"]["ap"]); res["best_by_train_cv_ap"] = best
mb, sb = full[best]
res["pass_rule"] = {"heldout_prec_at_recall_0.55": res["models"][best]["heldout"]["prec_at_recall_0.55"], "bar": 0.40,
                    "passes": bool((res["models"][best]["heldout"]["prec_at_recall_0.55"] or 0) >= 0.40)}
# feature importance (permutation, held-out AP)
base = ap(y[ev], sb[ev]); imp = {}
for j, f in enumerate(FE):
    Xp = Xn.copy(); Xp[ev, j] = np.random.permutation(Xp[ev, j]); imp[f] = round(base - ap(y[ev], prob(mb, Xp)[ev]), 4)
res["perm_importance_ap_drop"] = dict(sorted(imp.items(), key=lambda t: -t[1])[:8])
if best == "logistic":
    w = mb.weight.detach().numpy()[0]; res["logistic_top_weights"] = sorted(((f, round(float(v), 2)) for f, v in zip(FE, w)), key=lambda t: -abs(t[1]))[:8]

# --- E145 with the learned flag in place of its bundle feature
flag = {(r["board"], r["net"]): float(sb[i]) for i, r in enumerate(rows)}
bsz = {(r["board"], r["net"]): r["n"] for r in rows}
# nets of the E145 table that are in grouped universe but dropped from `rows` (planes/no label) get the model's score too
allr = [json.loads(l) for l in open(OUT / "btable.jsonl")]
for r in allr:
    k = (r["board"], r["net"])
    if k not in flag:
        x = (np.array([fx(r)], dtype=np.float32) - mu) / sd
        flag[k] = float(prob(mb, x.astype(np.float32))[0]); bsz[k] = r["n"]
T = [json.loads(l) for l in open(OUT / "table.jsonl")]
FEATS = ["log_pads", "frac_top", "frac_bottom", "th_share", "span", "bbox_w", "bbox_h", "in_bundle", "bundle_size",
         "order_one_layer", "cs_top", "cs_bottom", "crossings", "cr_missing", "layers", "board_conns"]


def fx2(r, learned):
    n = r["pads"]; cr = r["crossings"] or 0
    k = (r["board"], r["net"])
    ib = flag.get(k, 0.0) if learned else float(r["in_bundle"])
    bs = bsz.get(k, 0) if learned else r["bundle_size"]
    return [math.log(n), r["pads_top"] / n, r["pads_bottom"] / n, r["th_share"], math.log1p(r["span_mm"]), math.log1p(r["bbox_w"]),
            math.log1p(r["bbox_h"]), ib, math.log1p(bs), float(r["order_one_layer"]),
            float("top" in r["common_side"]), float("bottom" in r["common_side"]), math.log1p(cr), float(r["crossings"] is None),
            r["layers"] / 4, math.log(max(r["board_conns"], 1))]


y2 = np.array([r["label_one_layer"] for r in T], dtype=np.float32); tr2 = np.array([r["split"] == "train" for r in T]); ev2 = ~tr2


def bal(yt, p):
    tp = ((yt == 1) & (p == 1)).sum(); fn = ((yt == 1) & (p == 0)).sum(); tn = ((yt == 0) & (p == 0)).sum(); fp = ((yt == 0) & (p == 1)).sum()
    return round(float((tp / max(tp + fn, 1) + tn / max(tn + fp, 1)) / 2), 4)


e145 = {}
for tag, learned in (("old_flag", False), ("learned_flag", True)):
    X2 = np.array([fx2(r, learned) for r in T], dtype=np.float32)
    m2, s2 = X2[tr2].mean(0), X2[tr2].std(0) + 1e-6; X2n = ((X2 - m2) / s2).astype(np.float32)
    e145[tag] = {}
    for kind in ("logistic", "mlp"):
        d_save = d; d = X2n.shape[1]
        mm = fit(kind, X2n[tr2], y2[tr2]); d = d_save
        pr = (prob(mm, X2n) > 0.5).astype(int)
        e145[tag][kind] = {"train_bal": bal(y2[tr2], pr[tr2]), "eval_bal": bal(y2[ev2], pr[ev2])}
res["e145_one_layer_call"] = e145

# --- counts on the 10 unclean Router v40 boards
Xd = ((np.array([fx(r) for r in dev], dtype=np.float32) - mu) / sd).astype(np.float32); sd_ = prob(mb, Xd)
t = thr[best]; cnt = {}
for i, r in enumerate(dev):
    c = cnt.setdefault(r["board"], {"grouped_nets": 0, "learned": 0, "designer_side_by_side": 0, "learned_and_designer": 0, "old_order_test": 0, "net_level": 0})
    c["grouped_nets"] += 1; c["learned"] += int(sd_[i] >= t); c["old_order_test"] += int(r["old"]); c["net_level"] += int(r["new"])
    if r["label"]:
        c["designer_side_by_side"] += 1; c["learned_and_designer"] += int(sd_[i] >= t)
res["dev_unclean_counts"] = {"threshold": round(t, 4), "boards": cnt}
(OUT / "bundle_finder.json").write_text(json.dumps(res, indent=1, default=float))
print(json.dumps({"best": best, "pass": res["pass_rule"], "base": {k: res["models"][k]["heldout"]["prec_at_recall_0.55"] for k in res["models"]},
                  "ap": {k: res["models"][k]["heldout"]["ap"] for k in res["models"]}, "e145": e145, "imp": res["perm_importance_ap_drop"]})[:1800])
