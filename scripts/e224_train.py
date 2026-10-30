"""E224 step1: train who-yields models on runs/builder/e224/*.json, split by board. Writes runs/builder/e224/read_data.json and model.pt"""
import json, sys, random
from pathlib import Path
import numpy as np, torch
sys.path.insert(0, ".")
from router.crossfeat import FEATS, CLASSES

OUT = Path("runs/builder/e224")
KB = "karabas-nano_karabas-nano-revB"
sp = json.load(open("runs/builder/e076/splits.json"))
split = {n: k for k in ("train", "val", "test") for n in sp[k]}
split.setdefault(KB, "karabas")


def load(names):
    X, y, bd = [], [], []
    for n in names:
        f = OUT / (n + ".json")
        if not f.exists():
            continue
        for r in json.load(open(f)).get("rows", []):
            X.append([r["f"][k] for k in FEATS]); y.append(CLASSES.index(r["who"])); bd.append(n)
    return np.array(X, dtype=np.float32), np.array(y), bd


def prep(X):
    X = X.copy()
    for k in ("d_s_near", "d_s_far", "d_b_near", "d_b_far", "blen", "crowd_top", "crowd_bot", "crowd_in", "n_cross_same", "bw", "n_s_pads"):
        X[:, FEATS.index(k)] = np.log1p(X[:, FEATS.index(k)])
    return X


def rule(X):  # pin-layer rule: whoever has a pin off its main layer yields; tie -> single
    s = X[:, FEATS.index("s_pin_main_frac")] < 1
    b = X[:, FEATS.index("b_pin_main_frac")] < 1
    return np.where(b & ~s, 1, 0)


def f1(y, p, k=4):
    out = []
    for c in range(k):
        tp = ((p == c) & (y == c)).sum(); fp = ((p == c) & (y != c)).sum(); fn = ((p != c) & (y == c)).sum()
        out.append(2 * tp / max(1, 2 * tp + fp + fn))
    return float(np.mean(out)), [round(float(v), 3) for v in out]


def report(y, p, P=None):
    d = y < 2
    pd_ = p
    r = {"acc_all": round(float((p == y).mean()), 4), "macro_f1": round(f1(y, p)[0], 4), "f1_per_class": f1(y, p)[1]}
    if P is not None:   # decided: restrict the choice to single/bundle
        pr = np.argmax(P[:, :2], 1)
        r["acc_decided"] = round(float((pr[d] == y[d]).mean()), 4)
    else:
        r["acc_decided"] = round(float((pd_[d] == y[d]).mean()), 4)
    cm = np.zeros((4, 4), int)
    for a, b in zip(y, p):
        cm[a, b] += 1
    r["confusion_rows_true_cols_pred"] = cm.tolist()
    return r


def fit(Xtr, ytr, Xva, yva, hidden, seed, epochs=300):
    torch.manual_seed(seed)
    d = Xtr.shape[1]
    m = torch.nn.Sequential(torch.nn.Linear(d, 4)) if not hidden else torch.nn.Sequential(
        torch.nn.Linear(d, hidden), torch.nn.ReLU(), torch.nn.Dropout(0.2), torch.nn.Linear(hidden, hidden), torch.nn.ReLU(), torch.nn.Linear(hidden, 4))
    opt = torch.optim.AdamW(m.parameters(), 3e-3, weight_decay=1e-3)
    Xt, yt, Xv, yv = map(torch.tensor, (Xtr, ytr, Xva, yva))
    best, bs = 1e9, None
    for ep in range(epochs):
        m.train()
        perm = torch.randperm(len(Xt))
        for i in range(0, len(Xt), 512):
            ix = perm[i:i + 512]
            opt.zero_grad(); torch.nn.functional.cross_entropy(m(Xt[ix]), yt[ix]).backward(); opt.step()
        m.eval()
        with torch.no_grad():
            l = torch.nn.functional.cross_entropy(m(Xv), yv).item()
        if l < best:
            best, bs = l, {k: v.clone() for k, v in m.state_dict().items()}
    m.load_state_dict(bs)
    m.eval()
    return m


def main():
    tr = [n for n, k in split.items() if k == "train"]
    ho = [n for n, k in split.items() if k in ("val", "test")]
    random.Random(0).shuffle(tr)
    nv = max(1, len(tr) // 10)
    Xa, ya, _ = load(tr[nv:]); Xv, yv, _ = load(tr[:nv]); Xh, yh, bh = load(ho); Xk, yk, _ = load([KB])
    ctr = np.bincount(ya, minlength=4)
    mu, sd = prep(Xa).mean(0), prep(Xa).std(0) + 1e-6
    z = lambda X: ((prep(X) - mu) / sd).astype(np.float32)
    out = {"train_boards": len(tr) - nv, "es_boards": nv, "heldout_boards": len(ho), "rows": {"train": len(ya), "es": len(yv), "heldout": len(yh)},
           "class_counts_all": {c: int(np.bincount(np.concatenate([ya, yv, yh, yk] if KB not in split or split[KB] == "karabas" else [ya, yv, yh]), minlength=4)[i]) for i, c in enumerate(CLASSES)},
           "class_counts_heldout": {c: int((yh == i).sum()) for i, c in enumerate(CLASSES)}, "karabas_in": split[KB]}
    maj = int(np.argmax(ctr))
    out["majority"] = report(yh, np.full(len(yh), maj)); out["majority"]["class"] = CLASSES[maj]
    out["rule"] = report(yh, rule(Xh)); out["rule_train"] = report(ya, rule(Xa))
    best = {}
    for name, hid in (("logistic", 0), ("mlp", 64)):
        ms = [fit(z(Xa), ya, z(Xv), yv, hid, s) for s in range(3)]
        def pr(X):
            with torch.no_grad():
                return torch.stack([torch.softmax(m(torch.tensor(z(X))), 1) for m in ms]).mean(0).numpy()
        Ph = pr(Xh); out[name] = report(yh, Ph.argmax(1), Ph); out[name + "_train"] = report(ya, pr(Xa).argmax(1), pr(Xa))
        Pk = pr(Xk)
        out[name + "_karabas"] = dict(report(yk, Pk.argmax(1), Pk), n=len(yk), rule=report(yk, rule(Xk)),
                                      predicted_counts=np.bincount(Pk.argmax(1), minlength=4).tolist(), actual_counts=np.bincount(yk, minlength=4).tolist())
        best[name] = ([m.state_dict() for m in ms], hid)
    # held-out decided-only training variant is not needed; save the MLP models
    torch.save({"feats": FEATS, "classes": CLASSES, "mu": mu, "sd": sd, "models": best}, OUT / "model.pt")
    (OUT / "read_data.json").write_text(json.dumps(out, indent=1))
    s = {k: out[k] for k in ("class_counts_all", "heldout_boards", "rows")}
    for k in ("majority", "rule", "logistic", "mlp"):
        s[k] = [out[k]["acc_all"], out[k]["acc_decided"], out[k]["macro_f1"]]
    print(json.dumps(s))


main()
