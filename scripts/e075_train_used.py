"""E075 step 2 part 1: retrain on USED edges only (wires>=1), q=0.9, same folds; export numpy weights for raw+used.
Run: uv run python scripts/e075_train_used.py -> runs/builder/e075/w_{raw,used}_fold{k}.npz"""
import glob
import json
import os

import numpy as np
import torch

D = "runs/builder/e075"
Q = 0.9
dev = "cuda" if torch.cuda.is_available() else "cpu"


def prep(X):
    X = X.copy()
    for i in (0, 1, 2):
        X[:, i] = np.log1p(X[:, i])
    X[:, 7] = np.log1p(np.maximum(X[:, 7], 0))
    return X


def export(net, mu, sd, path):
    sdict = {k.replace(".", "_"): v.cpu().numpy() for k, v in net.state_dict().items()}
    np.savez(path, mu=mu, sd=sd, **sdict)


def mk():
    return torch.nn.Sequential(torch.nn.Linear(11, 64), torch.nn.ReLU(), torch.nn.Linear(64, 64), torch.nn.ReLU(),
                               torch.nn.Linear(64, 1))


folds = json.load(open(f"{D}/folds.json"))
fold_of = {b: int(k) for k, v in folds.items() for b in v}
data = {}
for f in sorted(glob.glob(f"{D}/labels/*.npz")):
    b = os.path.basename(f)[:-4].split("__", 1)[1]
    z = np.load(f)
    data.setdefault(fold_of[b], []).append((z["X"], z["y"]))
cat = {k: (np.concatenate([a for a, _ in v]), np.concatenate([c for _, c in v])) for k, v in data.items()}
out = []
for k in range(5):
    old = torch.load(f"{D}/fold{k}.pt", weights_only=False)
    net0 = mk()
    net0.load_state_dict(old["state"])
    export(net0, old["mu"], old["sd"], f"{D}/w_raw_fold{k}.npz")
    Xtr = np.concatenate([cat[j][0] for j in range(5) if j != k])
    ytr = np.concatenate([cat[j][1] for j in range(5) if j != k]).astype(np.float32)
    m = ytr >= 1
    Xtr, ytr = Xtr[m], ytr[m]
    P = prep(Xtr)
    mu, sd = P.mean(0), P.std(0) + 1e-6
    net = mk().to(dev)
    xt = torch.tensor((P - mu) / sd, device=dev)
    yt = torch.tensor(ytr, device=dev)
    opt = torch.optim.Adam(net.parameters(), 2e-3)
    torch.manual_seed(k)
    n = len(xt)
    for ep in range(25):
        perm = torch.randperm(n, device=dev)
        for i in range(0, n, 4096):
            ix = perm[i:i + 4096]
            e = yt[ix] - net(xt[ix]).squeeze(1)
            loss = torch.maximum(Q * e, (Q - 1) * e).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
    export(net, mu, sd, f"{D}/w_used_fold{k}.npz")
    Xte, yte = cat[k]
    u = yte > 0
    with torch.no_grad():
        pr = net(torch.tensor((prep(Xte[u]) - mu) / sd, device=dev)).squeeze(1).cpu().numpy()
    lc = np.ceil(np.maximum(pr, 0) - 1e-6)
    cap = np.maximum(lc, Xte[u][:, 0])
    out.append(dict(fold=k, n=int(len(ytr)), exceed_used_only=float((yte[u] > lc).mean()),
                    exceed_max=float((yte[u] > cap).mean()), exceed_geom=float((yte[u] > Xte[u][:, 0]).mean())))
json.dump(out, open(f"{D}/heldout_used.json", "w"), indent=1)
print(json.dumps({k2: round(float(np.mean([o[k2] for o in out])), 3)
                  for k2 in ("exceed_geom", "exceed_max", "exceed_used_only")}))
