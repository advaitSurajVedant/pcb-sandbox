"""pcb-ldt0 step 3: net-pair model (torch MLP) vs same-part baselines, scored like scripts/grouping_step2.py.

usage: python3 -m router.learn.grouping_torch [--epochs N] [--device cpu|cuda]
Inputs: data/grouping/{labels,features,split.json}. Features: pads/parts/net names only (no tracks, vias, zones).
Label: step 1's (two nets in one bundle, gap < w + 2c). Pair universe = nets with 2..80 pads (as step 2).
Threshold: picked on 10 held-out TRAIN boards, never on val. Writes data/grouping/{step3_model.json,models/,pred/}.
"""
import argparse
import json
import math
import os
import random
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "data/grouping"
FEATS = ["shared_parts", "jaccard", "near_shared_d", "min_pad_d", "cent_d", "log_na", "log_nb", "nasb_ratio",
         "smd_a", "smd_b", "bot_a", "bot_b", "same_sheet", "pref_len", "bbox_ov", "span_a", "span_b", "same_n"]


def load_board(bid):
    f = json.load(open(D / "features" / f"{bid}.json"))
    nets = {}
    for n, pl in f["pads"].items():
        if 2 <= len(pl) <= 80:
            xy = np.array([[p["x"], p["y"]] for p in pl])
            nets[n] = {"xy": xy, "fp": np.array([p["fp"] for p in pl]), "smd": np.mean([p["smd"] for p in pl]),
                       "bot": np.mean([p["bottom"] for p in pl]), "parts": {p["fp"] for p in pl}}
    return nets


def sheet(n):
    return n.rsplit("/", 1)[0] if n.startswith("/") and "/" in n[1:] else ""


def pair_feat(a, b, na, nb):
    sh = a["parts"] & b["parts"]
    d = np.hypot(a["xy"][:, None, 0] - b["xy"][None, :, 0], a["xy"][:, None, 1] - b["xy"][None, :, 1])
    near = 99.0
    if sh:
        ma = np.isin(a["fp"], list(sh))
        mb = np.isin(b["fp"], list(sh))
        dd = d[np.ix_(ma, mb)]
        same = a["fp"][ma][:, None] == b["fp"][mb][None, :]
        if same.any():
            near = float(dd[same].min())
    ca, cb = a["xy"].mean(0), b["xy"].mean(0)
    lo = np.maximum(a["xy"].min(0), b["xy"].min(0))
    hi = np.minimum(a["xy"].max(0), b["xy"].max(0))
    ov = float(np.prod(np.clip(hi - lo, 0, None) > 0))
    pre = len(os.path.commonprefix([na, nb]))
    sa = float(np.hypot(*(a["xy"].max(0) - a["xy"].min(0))))
    sb = float(np.hypot(*(b["xy"].max(0) - b["xy"].min(0))))
    la, lb = len(a["xy"]), len(b["xy"])
    return [len(sh), len(sh) / len(a["parts"] | b["parts"]), min(near, 99.0), float(d.min()),
            float(np.hypot(*(ca - cb))), math.log(min(la, lb)), math.log(max(la, lb)), min(la, lb) / max(la, lb),
            min(a["smd"], b["smd"]), max(a["smd"], b["smd"]), min(a["bot"], b["bot"]), max(a["bot"], b["bot"]),
            float(sheet(na) == sheet(nb)), pre / max(1, min(len(na), len(nb))), ov, min(sa, sb), max(sa, sb),
            float(la == lb)]


def board_pairs(bid, neg_keep=1.0, rng=None):
    nets = load_board(bid)
    lab = json.load(open(D / "labels" / f"{bid}.json"))
    truth = set()
    for g in lab["bundles"]:
        truth |= {tuple(sorted(p)) for p in combinations([n for n in g["nets"] if n in nets], 2)}
    names = sorted(nets)
    X, y, P = [], [], []
    for na, nb in combinations(names, 2):
        pos = (na, nb) in truth
        if not pos and neg_keep < 1.0 and rng.random() > neg_keep:
            continue
        X.append(pair_feat(nets[na], nets[nb], na, nb))
        y.append(int(pos))
        P.append((na, nb))
    return np.array(X, dtype=np.float32).reshape(-1, len(FEATS)), np.array(y), P


def prf(pred, y):
    tp = int((pred & (y == 1)).sum())
    fp = int((pred & (y == 0)).sum())
    fn = int((~pred & (y == 1)).sum())
    p, r = tp / max(1, tp + fp), tp / max(1, tp + fn)
    return [round(p, 3), round(r, 3), round(2 * p * r / max(1e-9, p + r), 3)]


def f1(pred, y):
    return prf(pred, y)[2]


def components(pairs):
    par = {}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for a, b in pairs:
        par[find(a)] = find(b)
    g = {}
    for x in list(par):
        g.setdefault(find(x), []).append(x)
    return [sorted(v) for v in g.values() if len(v) > 1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=60)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="step3_model.json")
    ap.add_argument("--no-save", action="store_true", help="skip writing models/ and pred/")
    a = ap.parse_args()
    if hasattr(os, "sched_setaffinity") and a.device == "cpu":
        os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
    import torch
    torch.manual_seed(a.seed)
    rng = random.Random(a.seed)
    split = json.load(open(D / "split.json"))
    train_ids = sorted(k for k, v in split.items() if v == "train")
    val_ids = sorted(k for k, v in split.items() if v == "val")
    hold_ids = train_ids[::7][:10]
    fit_ids = [i for i in train_ids if i not in hold_ids]

    def build(ids, keep):
        Xs, ys, Ps = [], [], []
        for i in ids:
            X, y, P = board_pairs(i, keep, rng)
            Xs.append(X); ys.append(y); Ps.append(P)
        return Xs, ys, Ps
    fitX, fity, _ = build(fit_ids, 0.25)
    holdX, holdy, _ = build(hold_ids, 1.0)
    valX, valy, valP = build(val_ids, 1.0)
    Xf, yf = np.concatenate(fitX), np.concatenate(fity)
    Xh, yh = np.concatenate(holdX), np.concatenate(holdy)
    Xv, yv = np.concatenate(valX), np.concatenate(valy)

    # baselines; same_part_near cutoff picked on all train pairs (fit + hold)
    Xt, yt = np.concatenate([Xf, Xh]), np.concatenate([yf, yh])
    sp = lambda X: X[:, 0] > 0
    cands = [(f1((Xt[:, 0] > 0) & (Xt[:, 2] <= c), yt), c) for c in [0.5, 1, 1.5, 2, 3, 5, 8, 12, 20]]
    cut = max(cands)[1]
    step2 = json.load(open(D / "step2_baselines.json"))["val_prf"]
    base = {"rule": step2["rule"], "old_mlp": step2["old_mlp"], "same_part": prf(sp(Xv), yv),
            "same_part_near": prf(sp(Xv) & (Xv[:, 2] <= cut), yv)}

    mu, sd = Xt.mean(0), Xt.std(0) + 1e-6
    nz = lambda X: torch.tensor((X - mu) / sd, dtype=torch.float32)
    dev = a.device
    net = torch.nn.Sequential(torch.nn.Linear(len(FEATS), 64), torch.nn.ReLU(), torch.nn.Linear(64, 64), torch.nn.ReLU(),
                              torch.nn.Linear(64, 1)).to(dev)
    pw = torch.tensor((yf == 0).sum() / max(1, (yf == 1).sum()) * 0.5, device=dev)
    lossf = torch.nn.BCEWithLogitsLoss(pos_weight=pw)
    opt = torch.optim.Adam(net.parameters(), 2e-3, weight_decay=1e-4)
    Xft, yft = nz(Xf).to(dev), torch.tensor(yf, dtype=torch.float32, device=dev)
    score = lambda X: torch.sigmoid(net(nz(X).to(dev))).squeeze(1).detach().cpu().numpy()
    bestst, best_f, best_ep = None, -1, 0
    for ep in range(a.epochs):
        perm = torch.randperm(len(Xft), device=dev)
        for k in range(0, len(perm), 1024):
            idx = perm[k:k + 1024]
            opt.zero_grad()
            lossf(net(Xft[idx]).squeeze(1), yft[idx]).backward()
            opt.step()
        sh = score(Xh)
        fh = max(f1(sh >= t, yh) for t in np.linspace(0.05, 0.95, 19))
        if fh > best_f:
            best_f, best_ep, bestst = fh, ep + 1, {k: v.clone() for k, v in net.state_dict().items()}
    net.load_state_dict(bestst)
    sh = score(Xh)
    thr = max(np.linspace(0.05, 0.95, 37), key=lambda t: f1(sh >= t, yh))
    sv = score(Xv)
    model = prf(sv >= thr, yv)
    (D / "models").mkdir(exist_ok=True)
    if not a.no_save:
        torch.save({"state": net.state_dict(), "mu": mu, "sd": sd, "thr": float(thr), "feats": FEATS},
                   D / "models/pair_mlp.pt")
    (D / "pred").mkdir(exist_ok=True)
    o = 0
    for i, P in zip(val_ids, valP):
        m = sv[o:o + len(P)] >= thr
        o += len(P)
        if not a.no_save:
            (D / "pred" / f"{i}.json").write_text(json.dumps({"groups": components([p for p, k in zip(P, m) if k])}))
    bar = max(v[2] for v in base.values())
    out = {"baselines": {k: {"P": v[0], "R": v[1], "F1": v[2]} for k, v in base.items()},
           "same_part_near_cutoff_mm": cut, "bar_F1": bar,
           "model": {"P": model[0], "R": model[1], "F1": model[2], "threshold": round(float(thr), 3),
                     "epochs_best": best_ep, "epochs_run": a.epochs, "hold_F1": round(best_f, 3), "features": FEATS},
           "beats_bar": model[2] > bar, "margin_F1": round(model[2] - bar, 3),
           "val_pairs": int(len(yv)), "val_pos": int(yv.sum()),
           "leak_check": "features read pads/parts/net names only; no tracks, vias or zones; label = step 1 lane rule"}
    (D / a.out).write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("baselines", "bar_F1", "beats_bar", "margin_F1")}))
    print(json.dumps(out["model"]["F1"]), out["model"]["P"], out["model"]["R"])


if __name__ == "__main__":
    main()
