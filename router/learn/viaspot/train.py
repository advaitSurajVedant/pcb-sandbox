"""E125 step 2 (drafted in step 1): train the via-spot ranker with a listwise loss on the designers' via cells.

Data: runs/builder/e125/data/train_*.npz (see data.py). One example = one box (connection) and one of its positive cells; the
list = that cell + NNEG sampled negatives of the same box (half uniform, half the cells nearest the pads: the hard ones the
plain rule ranks first). Loss = softmax cross-entropy over the list. Per cell: a PATCH x PATCH crop of the 9 raster channels
(outside the board = blocked), the offsets to the two pads (mm, /10), the two pad-layer bit masks and the layer count.
Ranks are judged on the FULL box of the held-out authors (heldout_*.npz): rank of the designer cell and the top-40 share.

usage: tools/gpu-run e125-train uv run python -m router.learn.viaspot.train [epochs=8] [max_files=0] [batch=32]
       uv run python -m router.learn.viaspot.train 1 4 4 --dry      (one tiny batch, foreground)
"""
import glob
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as Fn

DATA = Path("runs/builder/e125/data")
OUT = Path("runs/builder/e125")
PATCH = 32
NNEG = 255
CH = 9
NF = 11   # pad a offset (dx, dy, dist), pad b offset, per layer (pad a bit + 2 x pad b bit), layer count


def load(pattern, max_files=0):
    fs = sorted(glob.glob(str(DATA / pattern)))
    if max_files:
        fs = fs[:max_files]
    boxes = []
    for f in fs:
        z = np.load(f)
        meta = json.loads(str(z["meta"]))
        for i, m in enumerate(meta):
            boxes.append((m, z[f"crop{i}"], z[f"cells{i}"]))
    return boxes


def feats(m, cells_yx):
    """Per-cell scalar inputs: offsets to pads a and b (mm/10: dx, dy, dist), pad layer bits, layer count."""
    g, (oy, ox) = m["pitch"], m["origin"]
    px = m["gx0"] + (cells_yx[:, 1].astype(np.float32) + ox) * g
    py = m["gy0"] + (cells_yx[:, 0].astype(np.float32) + oy) * g
    f = np.zeros((len(px), NF), np.float32)
    for j, p in enumerate((m["a"], m["b"])):
        dx, dy = (p[0] - px) / 10, (p[1] - py) / 10
        f[:, 3 * j], f[:, 3 * j + 1], f[:, 3 * j + 2] = dx, dy, np.hypot(dx, dy)
    for L in range(4):
        f[:, 6 + L] = ((m["la"] >> L) & 1) + 2 * ((m["lb"] >> L) & 1)
    f[:, 10] = m["nl"] / 4
    return f


def patches(crop, cells_yx):
    pad = np.pad(crop, ((0, 0), (PATCH // 2, PATCH // 2), (PATCH // 2, PATCH // 2)), constant_values=1)
    out = np.empty((len(cells_yx), CH, PATCH, PATCH), np.float32)
    for i, (y, x) in enumerate(cells_yx):
        out[i] = pad[:, y:y + PATCH, x:x + PATCH]
    return out


class Net(nn.Module):
    def __init__(self, w=32):
        super().__init__()
        self.c = nn.Sequential(nn.Conv2d(CH, w, 3, padding=1), nn.ReLU(), nn.Conv2d(w, w, 3, padding=1, stride=2), nn.ReLU(),
                               nn.Conv2d(w, 2 * w, 3, padding=1, stride=2), nn.ReLU(), nn.Conv2d(2 * w, 2 * w, 3, padding=1, stride=2),
                               nn.ReLU(), nn.AdaptiveAvgPool2d(1), nn.Flatten())
        self.h = nn.Sequential(nn.Linear(2 * w + NF, 64), nn.ReLU(), nn.Linear(64, 1))

    def forward(self, p, f):
        return self.h(torch.cat([self.c(p), f], 1)).squeeze(1)


def sample(box, rng):
    m, crop, cells = box
    j = int(rng.choice(m["pos"]))
    n = len(cells)
    f_all = feats(m, cells)
    near = np.argsort(np.minimum(f_all[:, 2], f_all[:, 5]))[: max(NNEG, 1) * 4]
    neg = np.concatenate([rng.choice(n, NNEG // 2, replace=n < NNEG // 2), rng.choice(near, NNEG - NNEG // 2)])
    neg = neg[neg != j]
    ids = np.concatenate([[j], neg])
    return patches(crop, cells[ids]), f_all[ids]


def evaluate(net, boxes, dev, limit=60):
    ranks = []
    net.eval()
    with torch.no_grad():
        for m, crop, cells in boxes[:limit]:
            f = feats(m, cells)
            sc = []
            for s in range(0, len(cells), 4096):
                p = torch.from_numpy(patches(crop, cells[s:s + 4096])).to(dev)
                sc.append(net(p, torch.from_numpy(f[s:s + 4096]).to(dev)).cpu().numpy())
            sc = np.concatenate(sc)
            for j in m["pos"]:
                ranks.append(int((sc > sc[j]).sum()) + 1)
    net.train()
    r = sorted(ranks)
    return {"n": len(r), "median_rank": r[len(r) // 2] if r else None, "top40": round(sum(1 for x in r if x <= 40) / max(1, len(r)), 3)}


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    dry = "--dry" in sys.argv
    epochs = int(a[0]) if a else 8
    maxf = int(a[1]) if len(a) > 1 else 0
    bs = int(a[2]) if len(a) > 2 else 32
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    tr, ho = load("train_*.npz", maxf), load("heldout_*.npz", maxf)
    print({"train_boxes": len(tr), "heldout_boxes": len(ho), "dev": dev}, flush=True)
    net = Net().to(dev)
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
    rng = np.random.default_rng(0)
    t0, hist = time.time(), []
    for ep in range(epochs):
        order = rng.permutation(len(tr))
        tot = 0.0
        for s in range(0, len(order), bs):
            loss = 0.0
            for i in order[s:s + bs]:
                p, f = sample(tr[i], rng)
                sc = net(torch.from_numpy(p).to(dev), torch.from_numpy(f).to(dev))
                loss = loss + Fn.cross_entropy(sc[None], torch.zeros(1, dtype=torch.long, device=dev))
            loss = loss / len(order[s:s + bs])
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += float(loss)
            if dry:
                break
        ev = evaluate(net, ho, dev, 4 if dry else 60)
        hist.append({"epoch": ep, "loss": tot, "heldout": ev, "s": round(time.time() - t0)})
        print(hist[-1], flush=True)
        if dry:
            break
    if not dry:
        torch.save(net.state_dict(), OUT / "viaspot.pt")
        json.dump(hist, open(OUT / "train_hist.json", "w"))


if __name__ == "__main__":
    main()
