"""E317 step 2: crossing-picture CNN on two yes/no labels (A: bundle dives, B: other net dives) vs logreg.
Usage: e317_train.py [--folds 0,1,2,3,4] [--sizes 100,200,all] [--epochs 20] [--threads 8] [--out path]"""
import argparse, json, random, sys, time
from pathlib import Path
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as F

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "runs/builder/e317"


def bal(y, p):
    r = [float((p[y == c] == c).mean()) for c in (0, 1) if (y == c).any()]
    return float(np.mean(r))


def logreg(A, y, it=1500, lr=0.3, l2=1e-2):
    W = np.zeros((A.shape[1], 2))
    cnt = np.bincount(y, minlength=2).astype(float)
    sw = (1.0 / np.maximum(cnt, 1))[y] * len(y) / 2
    Y = np.eye(2)[y]
    for _ in range(it):
        Z = A @ W
        Z -= Z.max(1, keepdims=True)
        P = np.exp(Z); P /= P.sum(1, keepdims=True)
        W -= lr * (A.T @ (sw[:, None] * (P - Y)) / len(y) + l2 * W)
    return W


class Net(nn.Module):
    def __init__(s, w=(16, 32, 48, 64)):
        super().__init__()
        ch, L = 8, []
        for c in w:
            L += [nn.Conv2d(ch, c, 3, padding=1), nn.BatchNorm2d(c), nn.ReLU(), nn.MaxPool2d(2)]
            ch = c
        s.f = nn.Sequential(*L)
        s.h = nn.Linear(ch, 2)

    def forward(s, x):
        return s.h(s.f(x).mean((2, 3)))


def aug(x):
    if random.random() < .5: x = x.flip(3)
    if random.random() < .5: x = x.flip(2)
    return torch.rot90(x, random.randint(0, 3), (2, 3))


def predict(m, X, dev):
    m.eval(); out = []
    with torch.no_grad():
        for i in range(0, len(X), 512):
            out.append(m(X[i:i + 512].to(dev).float()).cpu())
    return torch.cat(out)


def fit_cnn(X, Y, tr, va, epochs, dev):
    """X uint8 tensor N,8,64,64; Y N,2 float. tr/va index arrays. returns model (best val)."""
    m = Net().to(dev)
    opt = torch.optim.AdamW(m.parameters(), 2e-3, weight_decay=1e-3)
    pw = []
    for j in range(2):
        p = Y[tr, j].mean().item(); pw.append((1 - p) / max(p, 1e-3))
    pw = torch.tensor(pw, device=dev)
    best, bs = None, -1
    for ep in range(epochs):
        m.train(); perm = np.random.permutation(tr)
        for i in range(0, len(perm), 128):
            ix = perm[i:i + 128]
            x = aug(X[ix].to(dev).float()); y = Y[ix].to(dev)
            loss = F.binary_cross_entropy_with_logits(m(x), y, pos_weight=pw)
            opt.zero_grad(); loss.backward(); opt.step()
        lo = predict(m, X[va], dev).numpy(); yv = Y[va].numpy().astype(int)
        s = np.mean([bal(yv[:, j], (lo[:, j] > 0).astype(int)) for j in range(2)])
        if s > bs:
            bs = s; best = {k: v.detach().clone() for k, v in m.state_dict().items()}
    m.load_state_dict(best)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folds", default="0,1,2,3,4"); ap.add_argument("--sizes", default="100,200,all")
    ap.add_argument("--epochs", type=int, default=20); ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--out", default=str(D / "train.json"))
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    z = np.load(D / "pics.npz")
    y4, H, bidx = z["y"], z["H"], z["board"]
    nb = len(z["boards"])
    Xb = np.unpackbits(z["X"], axis=1)[:, :8 * 4096].reshape(-1, 8, 64, 64)
    X = torch.from_numpy(Xb)
    Y = np.stack([np.isin(y4, (1, 2)), np.isin(y4, (0, 2))], 1).astype(np.float32)  # classes: single,bundle,both,neither
    Yt = torch.from_numpy(Y)
    order = list(range(nb)); random.Random(317).shuffle(order)
    fold_of = {b: i % 5 for i, b in enumerate(order)}
    fo = np.array([fold_of[b] for b in bidx])
    Z = H.copy()
    for j in (0, 1, 2, 4, 8, 9, 10): Z[:, j] = np.log1p(Z[:, j])
    rule = (H[:, 0] > 1).astype(int)  # narrower dives: 1 wire dives; A (bundle dives) is never predicted
    res = {"labels": "A=bundle dives (bundle+both), B=other net dives (single+both)", "folds": {}}
    for f in map(int, a.folds.split(",")):
        he = np.where(fo == f)[0]
        trb = [b for b in range(nb) if fold_of[b] != f]; random.Random(f).shuffle(trb)
        nv = max(1, len(trb) // 10); vab, trb = trb[:nv], trb[nv:]
        va = np.where(np.isin(bidx, vab))[0]
        mu, sd = Z[fo != f].mean(0), Z[fo != f].std(0) + 1e-6
        Af = np.hstack([(Z - mu) / sd, np.ones((len(Z), 1))])
        res["folds"][f] = {}
        for sz in a.sizes.split(","):
            t0 = time.time()
            use = trb if sz == "all" else trb[:int(sz)]
            tr = np.where(np.isin(bidx, use))[0]
            m = fit_cnn(X, Yt, tr, va, a.epochs, dev)
            lt, lh = predict(m, X[tr], dev).numpy(), predict(m, X[he], dev).numpy()
            r = {"n_boards": len(use), "n_cross": int(len(tr)), "secs": round(time.time() - t0, 1)}
            for j, nm in enumerate("AB"):
                W = logreg(Af[tr], Y[tr, j].astype(int))
                r[nm] = {"cnn_held": bal(Y[he, j].astype(int), (lh[:, j] > 0).astype(int)),
                         "cnn_train": bal(Y[tr, j].astype(int), (lt[:, j] > 0).astype(int)),
                         "lr_held": bal(Y[he, j].astype(int), (Af[he] @ W).argmax(1)),
                         "lr_train": bal(Y[tr, j].astype(int), (Af[tr] @ W).argmax(1))}
            r["B"]["rule_held"] = bal(Y[he, 1].astype(int), rule[he])
            r["A"]["rule_held"] = bal(Y[he, 0].astype(int), np.zeros(len(he), int))
            res["folds"][f][sz] = r
            print(f, sz, json.dumps(r), flush=True)
            Path(a.out).write_text(json.dumps(res, indent=1))
    # summary
    summ = {}
    for sz in a.sizes.split(","):
        for L in "AB":
            v = [(res["folds"][f][sz][L]["cnn_held"], res["folds"][f][sz][L]["lr_held"]) for f in res["folds"] if sz in res["folds"][f]]
            summ[f"{L}_{sz}"] = {"cnn_mean": round(float(np.mean([x[0] for x in v])), 3), "lr_mean": round(float(np.mean([x[1] for x in v])), 3),
                                 "folds_cnn_ge_lr+0.10": int(sum(x[0] >= x[1] + .10 for x in v)), "folds_cnn_le_lr+0.03": int(sum(x[0] <= x[1] + .03 for x in v))}
    res["summary"] = summ
    Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
