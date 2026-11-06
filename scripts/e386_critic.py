"""E386 step 1: window critic. Reads runs/builder/e386/windows.jsonl, 5 folds by board, ridge + MLP vs hand rule.
uv run python scripts/e386_critic.py   -> runs/builder/e386/table.md, results.json; prints <= 20 lines."""
import json, sys
from pathlib import Path
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs" / "builder" / "e386"
sys.path.insert(0, str(ROOT / "scripts"))
from section_score import spearman  # noqa: E402

rows = [json.loads(l) for l in open(OUT / "windows.jsonl")]
boards = sorted({r["board"] for r in rows})


def feat(r):
    o = r["ours"]
    nets = o["nets"]
    gm = o["gap_median"] if o["gap_median"] is not None else 1.5
    gs = o["gap_spread"] if o["gap_spread"] is not None else 0.0
    return [o["vias"], np.log1p(o["wire_mm"]), nets, o["vias"] / (nets + 1), o["crammed"], gm, gs, np.log1p(o["gap_n"]),
            r["opens"], o["lay_share"][0], o["lay_share"][1], o["pads"], o["pin_row"], np.log1p(o["sbs_mm"])]


X = np.array([feat(r) for r in rows], dtype=float)
Y = np.array([[r["parts"][0], r["parts"][1], r["score"]] for r in rows])
B = np.array([boards.index(r["board"]) for r in rows])
# hand rule, no fitting: more vias per crossing net, more crammed, more opens = worse (lower predicted score)
hand = -(X[:, 3] + X[:, 4] + X[:, 8])
rng = np.random.RandomState(0)
perm = rng.permutation(len(boards))
fold_of = {b: i % 5 for i, b in enumerate(perm)}
F = np.array([fold_of[b] for b in B])


def ridge(Xtr, ytr, Xte, lam=3.0):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    A = np.c_[(Xtr - mu) / sd, np.ones(len(Xtr))]
    w = np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ ytr)
    return np.c_[(Xte - mu) / sd, np.ones(len(Xte))] @ w


def mlp(Xtr, ytr, Xte):
    torch.manual_seed(0)
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    xt = torch.tensor((Xtr - mu) / sd, dtype=torch.float32)
    yt = torch.tensor(ytr, dtype=torch.float32)
    net = torch.nn.Sequential(torch.nn.Linear(xt.shape[1], 32), torch.nn.ReLU(), torch.nn.Linear(32, 16), torch.nn.ReLU(),
                              torch.nn.Linear(16, yt.shape[1]))
    opt = torch.optim.Adam(net.parameters(), 3e-3, weight_decay=1e-3)
    for _ in range(150):
        idx = torch.randperm(len(xt))
        for i in range(0, len(xt), 256):
            j = idx[i:i + 256]
            opt.zero_grad()
            torch.nn.functional.mse_loss(net(xt[j]), yt[j]).backward()
            opt.step()
    with torch.no_grad():
        return net(torch.tensor((Xte - mu) / sd, dtype=torch.float32)).numpy()


pred = {"ridge": np.zeros_like(Y), "mlp": np.zeros_like(Y)}
tr_sp = {"ridge": [], "mlp": []}
for f in range(5):
    tr, te = F != f, F == f
    pred["ridge"][te] = ridge(X[tr], Y[tr], X[te])
    pred["mlp"][te] = mlp(X[tr], Y[tr], X[te])
    for k, fn in (("ridge", ridge), ("mlp", mlp)):
        p = fn(X[tr], Y[tr], X[tr])
        tr_sp[k].append(np.mean([spearman(list(p[:, c]), list(Y[tr][:, c])) for c in range(3)]))
pred["hand"] = np.tile(hand[:, None], (1, 3))

res = {"windows": len(rows), "boards": len(boards)}
for arm in ("hand", "ridge", "mlp"):
    res[arm] = {"s_vias": spearman(list(pred[arm][:, 0]), list(Y[:, 0])), "s_sbs": spearman(list(pred[arm][:, 1]), list(Y[:, 1])),
                "score": spearman(list(pred[arm][:, 2]), list(Y[:, 2]))}
    hits, n = 0, 0
    for b in range(len(boards)):
        m = np.where(B == b)[0]
        if len(m) < 6:
            continue
        n += 1
        real = set(m[np.argsort(Y[m, 2], kind="stable")[:3]])
        pr = set(m[np.argsort(pred[arm][m, 2], kind="stable")[:3]])
        hits += bool(real & pr)
    res[arm]["worst3_hit"] = round(hits / n, 3)
    res[arm]["boards_scored"] = n
res["train_spearman_mean"] = {k: round(float(np.mean(v)), 3) for k, v in tr_sp.items()}
best = max(("ridge", "mlp"), key=lambda k: res[k]["s_vias"] + res[k]["s_sbs"])
h = res["hand"]
res["best"] = best
res["go"] = bool(res[best]["s_vias"] - h["s_vias"] >= .10 and res[best]["s_sbs"] - h["s_sbs"] >= .10 and res[best]["worst3_hit"] >= .5)
(OUT / "results.json").write_text(json.dumps(res, indent=1))
t = ["| arm | s_vias rho | s_sbs rho | score rho | worst-3 hit (boards) |", "|---|---|---|---|---|"]
for arm in ("hand", "ridge", "mlp"):
    a = res[arm]
    t.append(f"| {arm} | {a['s_vias']} | {a['s_sbs']} | {a['score']} | {a['worst3_hit']} ({a['boards_scored']}) |")
t += ["", f"Held-out, 5 folds by board, {len(rows)} active windows, {len(boards)} boards. Train Spearman (mean of 3 labels): {res['train_spearman_mean']}.",
      f"Best learned arm: {best}. GO = {res['go']}."]
(OUT / "table.md").write_text("\n".join(t) + "\n")
print("\n".join(t))
