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
import math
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


_AR = None


def prep(crop, dev):
    """Pad the box raster once (outside the board = blocked) and keep it on the device."""
    pad = np.pad(crop, ((0, 0), (PATCH // 2, PATCH // 2), (PATCH // 2, PATCH // 2)), constant_values=1)
    return torch.from_numpy(pad).to(dev)


def patches(padt, cells_yx):
    """(n, CH, PATCH, PATCH) float patches cut by index on the device; cells_yx is a long tensor (n, 2)."""
    global _AR
    if _AR is None or _AR.device != padt.device:
        _AR = torch.arange(PATCH, device=padt.device)
    yy = cells_yx[:, 0, None, None] + _AR[None, :, None]
    xx = cells_yx[:, 1, None, None] + _AR[None, None, :]
    return padt[:, yy, xx].permute(1, 0, 2, 3).float()


def rules(m, cells):
    """Plain-rule scores (lower = better) for every cell: a = distance to the pad line, b = distance to the nearest pad."""
    f = feats(m, cells)
    px = m["gx0"] + (cells[:, 1].astype(np.float64) + m["origin"][1]) * m["pitch"]
    py = m["gy0"] + (cells[:, 0].astype(np.float64) + m["origin"][0]) * m["pitch"]
    (ax, ay), (bx, by) = m["a"], m["b"]
    L = math.hypot(bx - ax, by - ay) or 1e-9
    ra = np.abs(-(px - ax) * (by - ay) / L + (py - ay) * (bx - ax) / L)
    return ra, np.minimum(f[:, 2], f[:, 5])


class Net(nn.Module):
    def __init__(self, w=32):
        super().__init__()
        self.c = nn.Sequential(nn.Conv2d(CH, w, 3, padding=1), nn.ReLU(), nn.Conv2d(w, w, 3, padding=1, stride=2), nn.ReLU(),
                               nn.Conv2d(w, 2 * w, 3, padding=1, stride=2), nn.ReLU(), nn.Conv2d(2 * w, 2 * w, 3, padding=1, stride=2),
                               nn.ReLU(), nn.AdaptiveAvgPool2d(1), nn.Flatten())
        self.h = nn.Sequential(nn.Linear(2 * w + NF, 64), nn.ReLU(), nn.Linear(64, 1))

    def forward(self, p, f):
        return self.h(torch.cat([self.c(p), f], 1)).squeeze(1)


def sample(box, rng, dev):
    m, padt, cells = box
    j = int(rng.choice(m["pos"]))
    n = len(cells)
    f_all = feats(m, cells)
    near = np.argsort(np.minimum(f_all[:, 2], f_all[:, 5]))[: NNEG * 4]
    neg = np.concatenate([rng.choice(n, NNEG // 2, replace=n < NNEG // 2), rng.choice(near, NNEG - NNEG // 2)])
    neg = neg[neg != j]
    ids = np.concatenate([[j], neg])
    c = torch.from_numpy(cells[ids].astype(np.int64)).to(dev)
    return patches(padt, c), torch.from_numpy(f_all[ids]).to(dev)


def ranks_of(sc, pos):
    return [int((sc < sc[j]).sum()) + 1 for j in pos]


def summ(r):
    r = sorted(r)
    n = max(1, len(r))
    return {"n": len(r), "median_rank": r[len(r) // 2] if r else None, "top40": round(sum(x <= 40 for x in r) / n, 3),
            "top200": round(sum(x <= 200 for x in r) / n, 3)}


def evaluate(net, boxes, dev, limit=0):
    """Rank of every designer cell among all cells of its box: the net and the two plain rules (same boxes)."""
    rn, ra_, rb_ = [], [], []
    net.eval()
    with torch.no_grad():
        for m, padt, cells in (boxes[:limit] if limit else boxes):
            f = feats(m, cells)
            sc = []
            for s in range(0, len(cells), 4096):
                c = torch.from_numpy(cells[s:s + 4096].astype(np.int64)).to(dev)
                sc.append(net(patches(padt, c), torch.from_numpy(f[s:s + 4096]).to(dev)).cpu().numpy())
            sc = -np.concatenate(sc)
            ra, rb = rules(m, cells)
            rn += ranks_of(sc, m["pos"])
            ra_ += ranks_of(ra, m["pos"])
            rb_ += ranks_of(rb, m["pos"])
    net.train()
    return {"net": summ(rn), "rule_pad_line": summ(ra_), "rule_nearest_pad": summ(rb_)}


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    dry = "--dry" in sys.argv
    epochs = int(a[0]) if a else 8
    maxf = int(a[1]) if len(a) > 1 else 0
    bs = int(a[2]) if len(a) > 2 else 32
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    opts = {x.split("=")[0]: x.split("=")[1] for x in sys.argv[1:] if x.startswith("--") and "=" in x}
    upto = int(opts.get("--upto", epochs))
    evalpart = opts.get("--eval")
    tr, ho = load("train_*.npz", maxf), load("heldout_*.npz", maxf)
    tr = [(m, prep(c, dev), y) for m, c, y in tr]
    ho = [(m, prep(c, dev), y) for m, c, y in ho]
    print({"train_boxes": len(tr), "heldout_boxes": len(ho), "dev": dev}, flush=True)
    net = Net().to(dev)
    opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, max(1, epochs))
    rng = np.random.default_rng(0)
    t0, hist, ep0 = time.time(), [], 0
    ck = OUT / "ckpt.pt"
    if evalpart:
        net.load_state_dict(torch.load(OUT / "viaspot.pt"))
        if evalpart == "train":
            boxes = [tr[i] for i in np.random.default_rng(1).permutation(len(tr))[:150]]
        else:
            k = int(evalpart[2:])
            boxes = ho[k::2]
        r = evaluate(net, boxes, dev)
        r["boxes"] = len(boxes)
        json.dump(r, open(OUT / f"eval_{evalpart}.json", "w"), indent=1)
        print(json.dumps(r), flush=True)
        return
    if ck.exists():
        c = torch.load(ck, weights_only=False)
        net.load_state_dict(c["net"])
        opt.load_state_dict(c["opt"])
        sched.load_state_dict(c["sched"])
        rng.bit_generator.state = c["rng"]
        hist = c["hist"]
        ep0 = c["ep"]
    tgt = torch.zeros(bs, dtype=torch.long, device=dev)
    for ep in range(ep0, min(epochs, upto)):
        order = rng.permutation(len(tr))
        tot, nb = 0.0, 0
        for s in range(0, len(order), bs):
            ids = order[s:s + bs]
            ps, fs = zip(*[sample(tr[i], rng, dev) for i in ids])
            n = [len(x) for x in ps]
            sc = net(torch.cat(ps), torch.cat(fs))
            lists = torch.nn.utils.rnn.pad_sequence(list(sc.split(n)), batch_first=True, padding_value=-1e9)
            loss = Fn.cross_entropy(lists, tgt[:len(ids)])
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += loss.item()
            nb += 1
            if nb % 10 == 0:
                print({"epoch": ep, "batch": nb, "loss": round(tot / nb, 4), "s": round(time.time() - t0)}, flush=True)
            if dry:
                break
        sched.step()
        h = {"epoch": ep, "loss": round(tot / max(1, nb), 4), "s": round(time.time() - t0)}
        if dry:
            h["heldout"] = evaluate(net, ho, dev, 4 if dry else 0)["net"]
        hist.append(h)
        print(h, flush=True)
        if dry:
            break
    if not dry:
        OUT.mkdir(parents=True, exist_ok=True)
        torch.save(net.state_dict(), OUT / "viaspot.pt")
        torch.save({"net": net.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(),
                    "rng": rng.bit_generator.state, "hist": hist, "ep": len(hist)}, ck)
        json.dump({"loss_per_epoch": hist, "epochs": epochs}, open(OUT / "loss.json", "w"), indent=1)
        return
        sub = [tr[i] for i in np.random.default_rng(1).permutation(len(tr))[:150]]
        res = {"loss_per_epoch": hist, "epochs": epochs, "train_eval_boxes": len(sub), "heldout_boxes": len(ho),
               "train": evaluate(net, sub, dev), "heldout": evaluate(net, ho, dev), "seconds": round(time.time() - t0)}
        json.dump(res, open(OUT / "train.json", "w"), indent=1)
        print(json.dumps({k: res[k] for k in ("train", "heldout")}), flush=True)


if __name__ == "__main__":
    main()
