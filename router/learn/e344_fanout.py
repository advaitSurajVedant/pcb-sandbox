"""E344 trainer: small CNN, window picture (6 channels + 2 coordinate channels) -> K points of the wire's path (mm, window frame).
usage: uv run python router/learn/e344_fanout.py --data runs/builder/e344/data --out runs/builder/e344/ckpt.pt [--steps N] [--max-samples N] [--device cpu|cuda]
Split by board with runs/builder/e076/splits.json (train / val). Loss: L1 on the points (the last, the exit point, weighted x3)."""
import argparse, json, sys, time
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))   # start by path from anywhere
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


def set_exit_target(X, Y):
    """channel 5 := a mark on the last column at the designer's own exit point (the label's last point), from the label"""
    X[:, 5] = 0
    j = Wn.W - 1
    i = np.clip(((Y[:, -1, 1].numpy() + Wn.V) / Wn.G).astype(int), 0, Wn.H - 1)
    for n, r in enumerate(i):
        X[n, 5, max(r - 1, 0):r + 2, j - 1:j + 1] = 1.0
    return X


def load(data, boards, max_samples=None, target="ribbon"):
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
    X, Y = torch.from_numpy(X.astype(np.float32)), torch.from_numpy(Y)
    return (set_exit_target(X, Y) if target == "exit" else X), Y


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


def train(data, out, target="ribbon", steps=2000, bs=64, lr=1e-3, max_samples=None, device="cpu", eval_every=0):
    """train one net; keep the best-val checkpoint (checked every eval_every steps, 0 = only at the end). Returns a summary dict."""
    torch.manual_seed(0); np.random.seed(0)
    sp = json.load(open(ROOT / "runs/builder/e076/splits.json"))
    Xt, Yt = load(data, sp["train"], max_samples, target)
    Xv, Yv = load(data, sp["val"], max_samples, target)
    dev = torch.device(device)
    net = Net().to(dev)
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=1e-4)
    t0, hist, best = time.time(), [], []
    def snap(step):
        r = {"train": evaluate(net, Xt[:1000], Yt[:1000], dev)}
        if Xv is not None:
            r["val"] = evaluate(net, Xv, Yv, dev)
        score = r.get("val", r["train"])["within_0.2"]
        if not best or score > best[0]:
            best[:] = [score, step, r, {k: v.detach().cpu().clone() for k, v in net.state_dict().items()}]
    for step in range(1, steps + 1):
        net.train()
        idx = torch.randint(0, len(Xt), (bs,))
        x, y = Xt[idx].to(dev), Yt[idx].to(dev)
        if np.random.rand() < 0.5:                       # mirror along the row: v -> -v (pads, target mark and label)
            x, y = x.flip(2), y * torch.tensor([1.0, -1.0], device=dev)
        l = loss_fn(net(x), y)
        opt.zero_grad(); l.backward(); opt.step()
        hist.append(float(l))
        if step % 25 == 0 or step == steps:
            print(json.dumps({"target": target, "step": step, "loss": round(float(np.mean(hist[-25:])), 4), "s": round(time.time() - t0, 1)}), flush=True)
        if (eval_every and step % eval_every == 0) or step == steps:
            snap(step)
    first, last = float(np.mean(hist[:25])), float(np.mean(hist[-25:]))
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state": best[3], "k": Wn.K, "target": target, "best_step": best[1], "eval": best[2], "first_loss": first, "last_loss": last}, out)
    return {"target": target, "ckpt": str(out), "best_step": best[1], "eval": best[2], "loss_first25": round(first, 4), "loss_last25": round(last, 4), "n_train": len(Xt), "n_val": 0 if Xv is None else len(Xv)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="runs/builder/e344/data")
    ap.add_argument("--out", default="runs/builder/e344/ckpt.pt")
    ap.add_argument("--target", choices=["ribbon", "exit"], default="ribbon")
    ap.add_argument("--steps", type=int, default=2000)
    ap.add_argument("--bs", type=int, default=64)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--max-samples", type=int, default=None)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    a = ap.parse_args()
    print(json.dumps(train(a.data, a.out, a.target, a.steps, a.bs, a.lr, a.max_samples, a.device)))


if __name__ == "__main__":
    main()
