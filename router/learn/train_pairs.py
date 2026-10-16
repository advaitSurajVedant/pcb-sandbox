"""pcb-ytr6 part 2: MLP on connection-pair features -> 'designer routes these side by side'.
Train on runs/builder/grouping-model/train/dataset.npz (non-suite boards); threshold picked on a held-out 15% of
train boards (by board); evaluate on the dev-v2 suite boards (suite/dataset.npz, never trained on): all and large
(> 250 pads), beside the groups.py rule applied to the same pairs. Writes runs/builder/grouping-model/step1.json.
usage: uv run python -m router.learn.train_pairs
"""
import json
import math
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
GM = ROOT / "runs/builder/grouping-model"
R_RULE = 1.6  # groups.py R = 4 pitches, pitch 0.4 mm (assumed typical track 0.2 + clearance 0.2)


def prf(y, p):
    tp = int(((y == 1) & (p == 1)).sum())
    fp = int(((y == 0) & (p == 1)).sum())
    fn = int(((y == 1) & (p == 0)).sum())
    pr = tp / max(1, tp + fp)
    rc = tp / max(1, tp + fn)
    return {"tp": tp, "fp": fp, "fn": fn, "precision": round(pr, 4), "recall": round(rc, 4),
            "f1": round(2 * pr * rc / max(1e-9, pr + rc), 4)}


def rule(X):
    d1, d2, cosang, La, Lb, perp, pov = X[:, 0], X[:, 1], np.abs(X[:, 3]), X[:, 5], X[:, 6], X[:, 15], X[:, 16]
    ends = (d1 <= R_RULE) & (d2 <= R_RULE)
    line = (La >= 2) & (Lb >= 2) & (cosang >= math.cos(math.radians(20))) & (perp <= R_RULE) & \
           (pov >= 2) & (pov >= 0.6 * np.minimum(La, Lb))
    return (ends | line).astype(int)


def main():
    torch.manual_seed(0)
    np.random.seed(0)
    tr, su = np.load(GM / "train/dataset.npz"), np.load(GM / "suite/dataset.npz")
    X, y, g = tr["X"], tr["y"].astype(np.float32), tr["g"]
    # transform: log1p on distances/lengths
    def tf(A):
        A = A.copy()
        for k in (0, 1, 2, 5, 6, 9, 10, 15, 16):
            A[:, k] = np.log1p(np.abs(A[:, k]))
        return A
    Xt = tf(X)
    mu, sd = Xt.mean(0), Xt.std(0) + 1e-6
    boards = np.unique(g)
    rng = np.random.default_rng(0)
    val_b = set(rng.choice(boards, int(0.15 * len(boards)), replace=False).tolist())
    vm = np.array([b in val_b for b in g])
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    net = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 64), torch.nn.ReLU(), torch.nn.Linear(64, 64),
                              torch.nn.ReLU(), torch.nn.Linear(64, 1)).to(dev)
    opt = torch.optim.Adam(net.parameters(), 2e-3)
    tx = torch.tensor((Xt[~vm] - mu) / sd, device=dev)
    ty = torch.tensor(y[~vm], device=dev)
    pw = torch.tensor((1 - ty.mean().item()) / max(1e-6, ty.mean().item()) ** 1, device=dev) ** 0.5
    lossf = torch.nn.BCEWithLogitsLoss(pos_weight=pw)
    for ep in range(40):
        perm = torch.randperm(len(tx), device=dev)
        for i in range(0, len(tx), 2048):
            idx = perm[i:i + 2048]
            opt.zero_grad()
            lossf(net(tx[idx]).squeeze(1), ty[idx]).backward()
            opt.step()

    def prob(A):
        with torch.no_grad():
            return torch.sigmoid(net(torch.tensor((tf(A) - mu) / sd, device=dev)).squeeze(1)).cpu().numpy()
    pv = prob(X[vm])
    best = max(((prf(y[vm].astype(int), (pv >= t).astype(int))["f1"], t) for t in np.arange(0.1, 0.95, 0.05)))
    thr = float(best[1])
    # suite sets
    names = [str(n) for n in su["names"]]
    dev_ids = {b["id"] for b in json.load(open(ROOT / "eval/suites/dev-v2.json"))["boards"]}
    dev_ids |= {i.removeprefix("pcbench__") for i in dev_ids}
    pads = {}
    for f in (ROOT / "runs/builder/pcb-eun4/dev-v2").glob("*.json"):
        if f.name != "ranking.json":
            r = json.load(open(f))
            pads[r["board"]] = pads[r["board"].removeprefix("pcbench__")] = r["pads"]
    in_dev = np.array([names[b] in dev_ids for b in su["g"]])
    large = np.array([pads.get(names[b], 0) > 250 for b in su["g"]])
    Xs, ys = su["X"], su["y"].astype(int)
    ps = (prob(Xs) >= thr).astype(int)
    pr = rule(Xs)
    out = {"informational": True, "train": {"boards": len(boards), "pairs": int(len(y)), "positives": int(y.sum())},
           "threshold": thr, "val_f1": round(best[0], 4), "features": list(tr["features"]),
           "suite_dev_v2": {"boards": int(len({names[b] for b in su["g"][in_dev]})), "pairs": int(in_dev.sum()),
                            "positives": int(ys[in_dev].sum())}}
    for tag, m in (("all_dev_v2", in_dev), ("large_dev_v2", in_dev & large)):
        out[tag] = {"boards": int(len({names[b] for b in su["g"][m]})), "pairs": int(m.sum()),
                    "positives": int(ys[m].sum()), "model": prf(ys[m], ps[m]), "groups_py_rule": prf(ys[m], pr[m])}
    (GM / "step1.json").write_text(json.dumps(out, indent=1))
    torch.save({"state": net.state_dict(), "mu": mu, "sd": sd, "thr": thr}, GM / "model_v1.pt")
    print(json.dumps({k: out[k] for k in ("threshold", "val_f1", "all_dev_v2", "large_dev_v2")}))


if __name__ == "__main__":
    main()
