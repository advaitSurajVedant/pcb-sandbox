"""E177: train the E167 via-open MLP (16 hidden, 3 seeds, all rows in runs/builder/e167/rows) and save numpy weights to
runs/builder/e177/model.npz for router/fr_keepout/e177.py. Rows of the three target boards are dropped if present."""
import sys
from pathlib import Path
import numpy as np
import torch

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "scripts"))
import e167_train as T

rows = T.load_rows(str(root / "runs/builder/e167/rows"))
skip = ("PSLab", "120-channel", "Aleste-520EX")
rows = [r for r in rows if not any(s in r["board"] for s in skip)]
X = T.feature_matrix(rows)
y = np.array([1 if r["label"] == "open_via" else 0 for r in rows], dtype=np.float32)
out = {"seeds": 3}
for s in range(3):
    torch.manual_seed(s)
    mu, sd = X.mean(0), X.std(0) + 1e-6
    Xt = torch.tensor((X - mu) / sd, dtype=torch.float32)
    yt = torch.tensor(y)
    net = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 16), torch.nn.ReLU(), torch.nn.Linear(16, 1))
    pw = torch.tensor((len(y) - float(y.sum())) / max(float(y.sum()), 1.0))
    lossf = torch.nn.BCEWithLogitsLoss(pos_weight=pw)
    opt = torch.optim.Adam(net.parameters(), lr=0.02, weight_decay=1e-3)
    for _ in range(200):
        opt.zero_grad()
        lossf(net(Xt).squeeze(1), yt).backward()
        opt.step()
    out.update({f"mu{s}": mu, f"sd{s}": sd, f"w0_{s}": net[0].weight.detach().numpy(), f"b0_{s}": net[0].bias.detach().numpy(),
                f"w1_{s}": net[2].weight.detach().numpy(), f"b1_{s}": net[2].bias.detach().numpy()})
(root / "runs/builder/e177").mkdir(parents=True, exist_ok=True)
np.savez(root / "runs/builder/e177/model.npz", **out)
print({"rows": len(rows), "pos": int(y.sum())})
