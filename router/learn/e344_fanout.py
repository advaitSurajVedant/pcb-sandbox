"""E344 trainer: small CNN, window picture (6 channels + 2 coordinate channels) -> K points of the wire's path (mm, window frame).
usage: uv run python -m router.learn.e344_fanout --data runs/builder/e344/data --out runs/builder/e344/ckpt.pt [--steps N] [--max-samples N] [--device cpu|cuda]
Split by board with runs/builder/e076/splits.json (train / val). Loss: L1 on the points (the last, the exit point, weighted x3)."""
import argparse, json, time
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
from router.learn import e344_windows as Wn

ROOT = Path(__file__).resolve().parents[2]


class Net(nn.Module):
    def __init__(self, c_in=Wn.C + 2, k=Wn.K, width=32):
        super().__init__()
        def blk(i, o):
            return nn.Sequential(nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(), nn.MaxPool2d(2))
        self.enc = nn.Sequential(blk(c_in, width), blk(width, width * 2), blk(width * 2, width * 2), blk(width * 2, width * 4))
        self.pool = nn.AdaptiveAvgPool2d((3, 4))
        self.head = nn.Sequential(nn.Flatten(), nn.Linear(width * 4 * 12, 256), nn.ReLU(), nn.Linear(256, (k - 1) * 2))
        self.k = k

    def forward(self, x):
        b = x.shape[0]
        u = torch.linspace(-1, 1, Wn.W, device=x.device).view(1, 1, 1, -1).expand(b, 1, Wn.H, Wn.W)
        v = torch.linspace(-1, 1, Wn.H, device=x.device).view(1, 1, -1, 1).expand(b, 1, Wn.H, Wn.W)
        y = self.head(self.pool(self.enc(torch.cat([x, u, v], 1)))).view(b, self.k - 1, 2)
        return torch.cat([torch.zeros(b, 1, 2, device=x.device), y], 1)   # the first point is the pin (0, 0)


def load(data, boards, max_samples=None):
    X, Y = [], []
    for n in sorted(boards):
        f = Path(data) / (n + ".npz")
        if f.exists():
            z = np.load(f)
            X.append(z["x"]); Y.append(z["y"])
    if not X:
        return None, None
    X, Y = np.concatenate(X), np.concatenate(Y)
    if max_samples:
        X, Y = X[:max_samples], Y[:max_samples]
    return torch.from_numpy(X.astype(np.float32)), torch.from_numpy(Y)


def loss_fn(p, y):
    w = torch.ones(Wn.K, device=p.device); w[-1] = 3.0
    return ((p - y).abs().sum(-1) * w).mean() / w.mean()


@torch.no_grad()
def evaluate(net, X, Y, dev):
    net.eval()
    P = torch.cat([net(X[i:i + 256].to(dev)).cpu() for i in range(0, len(X), 256)])
    l1 = float((P - Y).abs().sum(-1).mean())
    ok = float(np.mean([bool(Wn.close(P[i].numpy(), Y[i].numpy())) for i in range(len(X))]))
    return {"l1_mm": round(l1, 4), "within_0.2": round(ok, 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="runs/builder/e344/data")
    ap.add_argument("--out", default="runs/builder/e344/ckpt.pt")
    ap.add_argument("--steps", type=int, default=2000)
    ap.add_argument("--bs", type=int, default=64)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--max-samples", type=int, default=None)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args()
    torch.manual_seed(0); np.random.seed(0)
    sp = json.load(open(ROOT / "runs/builder/e076/splits.json"))
    Xt, Yt = load(a.data, sp["train"], a.max_samples)
    Xv, Yv = load(a.data, sp["val"], a.max_samples)
    dev = torch.device(a.device)
    net = Net().to(dev)
    opt = torch.optim.AdamW(net.parameters(), lr=a.lr, weight_decay=1e-4)
    t0, hist = time.time(), []
    for step in range(1, a.steps + 1):
        net.train()
        idx = torch.randint(0, len(Xt), (a.bs,))
        x, y = Xt[idx].to(dev), Yt[idx].to(dev)
        if np.random.rand() < 0.5:                       # mirror along the row: v -> -v (pads and label)
            x, y = x.flip(2), y * torch.tensor([1.0, -1.0], device=dev)
        l = loss_fn(net(x), y)
        opt.zero_grad(); l.backward(); opt.step()
        hist.append(float(l))
        if step % 25 == 0 or step == a.steps:
            print(json.dumps({"step": step, "loss": round(float(np.mean(hist[-25:])), 4), "s": round(time.time() - t0, 1)}), flush=True)
    res = {"train": evaluate(net, Xt[:1000], Yt[:1000], dev)}
    if Xv is not None:
        res["val"] = evaluate(net, Xv, Yv, dev)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state": net.state_dict(), "k": Wn.K, "eval": res, "first_loss": float(np.mean(hist[:25])), "last_loss": float(np.mean(hist[-25:]))}, a.out)
    print(json.dumps({"saved": a.out, "eval": res, "loss_first25": round(float(np.mean(hist[:25])), 4), "loss_last25": round(float(np.mean(hist[-25:])), 4)}))


if __name__ == "__main__":
    main()
