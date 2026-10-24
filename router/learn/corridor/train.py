"""E076 corridor U-Net: train on designers' routed boards, check (a) built in.

x: 9 ch (own pads F,B; other pads F,B; through-hole; blocked; edge; density; crowd), y: copper F, B, via.
Check (a): share of the designer's route tiles inside the top-K model tiles vs the K tiles nearest to the
pad MST (L-shaped edges), K = 2x route tiles; PASS if model - baseline >= +10 points on test.
"""
import argparse
import json
import os
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
CORPUS = os.path.join(ROOT, "runs/builder/e076/corpus")
SPLITS = os.path.join(ROOT, "runs/builder/e076/splits.json")
G = 64


def load(boards, limit=None, seed=0):
    xs, ys = [], []
    for b in boards:
        p = os.path.join(CORPUS, b + ".npz")
        if not os.path.exists(p):
            continue
        d = np.load(p)
        if len(d["x"]):
            xs.append(d["x"])
            ys.append(d["y"])
    x = np.concatenate(xs)
    y = np.concatenate(ys)
    if limit and len(x) > limit:
        i = np.sort(np.random.RandomState(seed).choice(len(x), limit, replace=False))
        x, y = x[i], y[i]
    return x, y


def block(i, o):
    return nn.Sequential(nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(inplace=True),
                         nn.Conv2d(o, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(inplace=True))


class UNet(nn.Module):
    def __init__(self, cin=9, cout=3, base=32, levels=4):
        super().__init__()
        ch = [base * 2 ** i for i in range(levels)]
        self.down = nn.ModuleList()
        c = cin
        for o in ch:
            self.down.append(block(c, o))
            c = o
        self.mid = block(ch[-1], ch[-1] * 2)
        self.up = nn.ModuleList()
        self.dec = nn.ModuleList()
        c = ch[-1] * 2
        for o in reversed(ch):
            self.up.append(nn.ConvTranspose2d(c, o, 2, stride=2))
            self.dec.append(block(2 * o, o))
            c = o
        self.out = nn.Conv2d(c, cout, 1)

    def forward(self, x):
        sk = []
        for d in self.down:
            x = d(x)
            sk.append(x)
            x = F.max_pool2d(x, 2)
        x = self.mid(x)
        for u, d in zip(self.up, self.dec):
            x = d(torch.cat([u(x), sk.pop()], 1))
        return self.out(x)


def augment(x, y):
    """random one of 8 flips/rotations x F/B layer swap, per sample (float NCHW)."""
    n = x.shape[0]
    r = torch.randint(0, 8, (n,))
    sw = torch.rand(n) < 0.5
    xo, yo = x.clone(), y.clone()
    for k in range(8):
        m = r == k
        if not m.any():
            continue
        xs, ys = x[m], y[m]
        if k >= 4:
            xs, ys = xs.flip(3), ys.flip(3)
        xo[m] = torch.rot90(xs, k % 4, (2, 3))
        yo[m] = torch.rot90(ys, k % 4, (2, 3))
    s = sw.nonzero().flatten()
    if len(s):
        xo[s] = xo[s][:, [1, 0, 3, 2, 4, 5, 6, 7, 8]]
        yo[s] = yo[s][:, [1, 0, 2]]
    return xo, yo


def loss_fn(lg, y, pw):
    bce = F.binary_cross_entropy_with_logits(lg, y, pos_weight=pw)
    p = torch.sigmoid(lg)
    inter = (p * y).sum((2, 3))
    den = p.sum((2, 3)) + y.sum((2, 3))
    dice = 1 - ((2 * inter + 1) / (den + 1)).mean()
    return bce + dice


@torch.no_grad()
def predict(model, x, dev, bs=256):
    model.eval()
    out = []
    for i in range(0, len(x), bs):
        xb = torch.from_numpy(x[i:i + bs]).to(dev).float() / 255.0
        out.append(torch.sigmoid(model(xb)).amax(1).cpu().numpy())
    return np.concatenate(out)  # N,64,64 max(pF,pB,pVia)


def l_path(a, b):
    (r0, c0), (r1, c1) = a, b
    return ([(r0, c) for c in range(min(c0, c1), max(c0, c1) + 1)]
            + [(r, c1) for r in range(min(r0, r1), max(r0, r1) + 1)])


def baseline_score(x, route, ks):
    """per net: K nearest tiles (Manhattan) to the pad-MST L paths; share of route tiles inside, per K multiple."""
    rr, cc = np.mgrid[0:G, 0:G]
    res = np.zeros((len(x), len(ks)))
    for n in range(len(x)):
        r = route[n]
        nr = int(r.sum())
        if nr == 0:
            res[n] = np.nan
            continue
        pads = np.unique(np.concatenate([np.argwhere(x[n, 0] > 0), np.argwhere(x[n, 1] > 0)]), axis=0)
        if len(pads) == 0:
            pads = np.argwhere(r)[:1]
        inT = [0]
        rest = list(range(1, len(pads)))
        path = [tuple(pads[0])]
        while rest:
            best = None
            for j in rest:
                dd = np.abs(pads[inT] - pads[j]).sum(1)
                i = int(dd.argmin())
                if best is None or dd[i] < best[0]:
                    best = (dd[i], j, inT[i])
            _, j, i = best
            path += l_path(tuple(pads[i]), tuple(pads[j]))
            inT.append(j)
            rest.remove(j)
        P = np.array(path)
        dist = (np.abs(rr[..., None] - P[:, 0]) + np.abs(cc[..., None] - P[:, 1])).min(2).ravel()
        order = np.argsort(dist, kind="stable")
        rf = r.ravel()
        for q, m in enumerate(ks):
            k = min(int(round(m * nr)), G * G)
            res[n, q] = rf[order[:k]].sum() / nr
    return res


def model_score(prob, route, ks):
    res = np.zeros((len(prob), len(ks)))
    for n in range(len(prob)):
        r = route[n].ravel()
        nr = int(r.sum())
        if nr == 0:
            res[n] = np.nan
            continue
        order = np.argsort(-prob[n].ravel(), kind="stable")
        for q, m in enumerate(ks):
            res[n, q] = r[order[:min(int(round(m * nr)), G * G)]].sum() / nr
    return res


def evaluate(model, x, y, dev, ks=(1, 2, 3)):
    route = y.any(1)
    prob = predict(model, x, dev)
    m = np.nanmean(model_score(prob, route, ks), 0)
    b = np.nanmean(baseline_score(x, route, ks), 0)
    return {"model": {f"{k}x": float(v) for k, v in zip(ks, m)},
            "baseline": {f"{k}x": float(v) for k, v in zip(ks, b)}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="run")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--max-min", type=float, default=40)
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--time-batch", action="store_true")
    a = ap.parse_args()
    torch.manual_seed(76)
    np.random.seed(76)
    dev = torch.device("cpu" if a.smoke else ("cuda" if torch.cuda.is_available() else "cpu"))
    sp = json.load(open(SPLITS))
    xt, yt = load(sp["train"], 300 if a.smoke else None)
    xv, yv = load(sp["val"], 100 if a.smoke else None)
    xe, ye = load(sp["test"], 100 if a.smoke else None)
    epochs = 1 if a.smoke else a.epochs
    print(f"device {dev} train {len(xt)} val {len(xv)} test {len(xe)}", flush=True)
    rate = float(yt.mean())
    pw = torch.tensor(min((1 - rate) / max(rate, 1e-6), 50.0)).to(dev)
    model = UNet().to(dev)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    out_dir = os.path.join(ROOT, "runs/builder/e076/train", a.tag)
    os.makedirs(out_dir, exist_ok=True)
    t0 = time.time()
    best = (-9, -1, None)
    hist = []
    bs = 64
    for ep in range(epochs):
        model.train()
        perm = np.random.permutation(len(xt))
        tl = 0.0
        nb = 0
        te = time.time()
        for i in range(0, len(perm), bs):
            idx = np.sort(perm[i:i + bs])
            xb = torch.from_numpy(xt[idx]).float() / 255.0
            yb = torch.from_numpy(yt[idx]).float()
            xb, yb = augment(xb, yb)
            xb, yb = xb.to(dev), yb.to(dev)
            l = loss_fn(model(xb), yb, pw)
            opt.zero_grad()
            l.backward()
            opt.step()
            tl += float(l)
            nb += 1
            if a.time_batch and nb == 3:
                print(f"3 batches {time.time() - te:.1f}s on {dev}", flush=True)
                return
            if time.time() - t0 > a.max_min * 60:
                break
        sched.step()
        v = evaluate(model, xv, yv, dev, ks=(2,))
        gap = v["model"]["2x"] - v["baseline"]["2x"]
        hist.append(dict(epoch=ep, loss=tl / max(nb, 1), val=v, gap=gap, sec=time.time() - te))
        print(f"ep {ep} loss {tl / max(nb, 1):.4f} val model {v['model']['2x']:.3f} base {v['baseline']['2x']:.3f} "
              f"gap {gap:+.3f} {time.time() - te:.0f}s", flush=True)
        if gap > best[0]:
            best = (gap, ep, {k: t.detach().cpu().clone() for k, t in model.state_dict().items()})
        if time.time() - t0 > a.max_min * 60:
            print("wall cap")
            break
    model.load_state_dict(best[2])
    torch.save(best[2], os.path.join(out_dir, "model.pt"))
    test = evaluate(model, xe, ye, dev)
    val = evaluate(model, xv, yv, dev)
    d = test["model"]["2x"] - test["baseline"]["2x"]
    res = dict(tag=a.tag, smoke=a.smoke, best_epoch=best[1], val_best=val, test=test, test_gap_2x=d,
               PASS="yes" if d >= 0.10 else "no", per_epoch=hist, n=dict(train=len(xt), val=len(xv), test=len(xe)))
    json.dump(res, open(os.path.join(out_dir, "check_a.json"), "w"), indent=1)
    print(f"check_a {res['PASS']}: test 2x model {test['model']['2x']:.3f} baseline {test['baseline']['2x']:.3f} "
          f"gap {d:+.3f} best_ep {best[1]}")


if __name__ == "__main__":
    main()
