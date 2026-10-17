"""pcb-3mqp part 1: threshold sweep (validation only) and model v2 (geometry + board-context features).
Features of v2 (all computable from bare router connections {id, net, a, b}):
  d_ss, d_ee, d_min_sum, cos_angle, len_ratio, len_a, len_b, perp_off, proj_overlap  (geometric, from v1)
  + ctx: d_min_sum / board median connection length, rank of d_min_sum among the board's candidate pairs (0..1),
    log board connection count.
Also fits a geometry-only twin without ctx? No: one change. v1 (17 features) is only re-scored.
Writes runs/builder/grouping-model/step2.json and model_v2.pt. Informational.
usage: uv run python -m router.learn.train_pairs2
"""
import json
from pathlib import Path

import numpy as np
import torch

from router.learn.train_pairs import GM, ROOT, prf, rule

GEO = [0, 1, 2, 3, 4, 5, 6, 15, 16]
LOGK = (0, 1, 2, 5, 6, 15, 16)  # indices in the full 17 feature vector that get log1p


def board_ctx(X, g, nconn):
    """per-pair context [d_min_sum/median_len, rank, log nconn]; g = board id per pair; nconn[g] = connections."""
    out = np.zeros((len(X), 3), dtype=np.float32)
    for b in np.unique(g):
        m = np.where(g == b)[0]
        L = np.concatenate([X[m, 5], X[m, 6]])
        med = max(float(np.median(L)), 1e-3)
        d = X[m, 2]
        rk = d.argsort().argsort() / max(1, len(m) - 1)
        out[m, 0] = d / med
        out[m, 1] = rk
        out[m, 2] = np.log(max(2, nconn[b]))
    return out


def feats(X, ctx, cols=GEO):
    A = X[:, cols].copy()
    for j, k in enumerate(cols):
        if k in LOGK or k in (9, 10):
            A[:, j] = np.log1p(np.abs(A[:, j]))
    C = ctx.copy()
    C[:, 0] = np.log1p(C[:, 0])
    return np.concatenate([A, C], 1).astype(np.float32)


def nconn_of(split):
    """connections per board = max index seen in a/b + 1 (cheap, from the pairs files)."""
    names = [str(n) for n in np.load(GM / f"{split}/dataset.npz")["names"]]
    out = []
    for n in names:
        z = np.load(GM / f"{split}/pairs/{n}.npz")
        out.append(len(z["conn_net"]))
    return np.array(out)


def fit(tx, ty, d_in, dev, width, seed=0, epochs=40):
    torch.manual_seed(seed)
    net = torch.nn.Sequential(torch.nn.Linear(d_in, width), torch.nn.ReLU(), torch.nn.Linear(width, width),
                              torch.nn.ReLU(), torch.nn.Linear(width, 1)).to(dev)
    opt = torch.optim.Adam(net.parameters(), 2e-3)
    pw = torch.tensor((1 - ty.mean().item()) / max(1e-6, ty.mean().item()), device=dev) ** 0.5
    lossf = torch.nn.BCEWithLogitsLoss(pos_weight=pw)
    for _ in range(epochs):
        perm = torch.randperm(len(tx), device=dev)
        for i in range(0, len(tx), 2048):
            idx = perm[i:i + 2048]
            opt.zero_grad()
            lossf(net(tx[idx]).squeeze(1), ty[idx]).backward()
            opt.step()
    return net


def pick(y, p):
    """validation rule: highest threshold-precision among thresholds with recall >= .6; else best F1."""
    rows = []
    for t in np.round(np.arange(0.05, 0.96, 0.05), 2):
        r = prf(y, (p >= t).astype(int))
        rows.append({"t": float(t), "precision": r["precision"], "recall": r["recall"], "f1": r["f1"]})
    ok = [r for r in rows if r["recall"] >= 0.6]
    ch = max(ok, key=lambda r: r["precision"]) if ok else max(rows, key=lambda r: r["f1"])
    return rows, ch["t"], bool(ok)


def main():
    np.random.seed(0)
    tr, su = np.load(GM / "train/dataset.npz"), np.load(GM / "suite/dataset.npz")
    X, y, g = tr["X"], tr["y"].astype(np.float32), tr["g"]
    dev = "cpu"
    torch.set_num_threads(8)
    s1 = json.load(open(GM / "step1.json"))
    # same validation split as step 1
    boards = np.unique(g)
    rng = np.random.default_rng(0)
    val_b = set(rng.choice(boards, int(0.15 * len(boards)), replace=False).tolist())
    vm = np.array([b in val_b for b in g])
    # ---- v1 sweep (re-create v1 outputs from model_v1.pt)
    ck = torch.load(GM / "model_v1.pt", weights_only=False)
    n1 = torch.nn.Sequential(torch.nn.Linear(17, 64), torch.nn.ReLU(), torch.nn.Linear(64, 64), torch.nn.ReLU(),
                             torch.nn.Linear(64, 1))
    n1.load_state_dict(ck["state"])

    def tf1(A):
        A = A.copy()
        for k in (0, 1, 2, 5, 6, 9, 10, 15, 16):
            A[:, k] = np.log1p(np.abs(A[:, k]))
        return A

    def p1(A):
        with torch.no_grad():
            return torch.sigmoid(n1(torch.tensor(((tf1(A) - ck["mu"]) / ck["sd"]).astype(np.float32)))).squeeze(1).numpy()
    sweep1, thr1, ok1 = pick(y[vm].astype(int), p1(X[vm]))
    # ---- v2
    ncs = nconn_of("suite")
    nct = nconn_of("train")
    Ft = feats(X, board_ctx(X, g, nct))
    mu, sd = Ft[~vm].mean(0), Ft[~vm].std(0) + 1e-6
    tx = torch.tensor((Ft[~vm] - mu) / sd)
    ty = torch.tensor(y[~vm])
    net = fit(tx, ty, Ft.shape[1], dev, 96)

    def p2(F):
        with torch.no_grad():
            return torch.sigmoid(net(torch.tensor(((F - mu) / sd).astype(np.float32)))).squeeze(1).numpy()
    sweep2, thr2, ok2 = pick(y[vm].astype(int), p2(Ft[vm]))
    # ---- v2f: all 17 features + ctx (needs part/pitch/smd data the router's bare conns do not carry)
    ALL = list(range(17))
    cx_t = board_ctx(X, g, nct)
    Ff = feats(X, cx_t, ALL)
    muf, sdf = Ff[~vm].mean(0), Ff[~vm].std(0) + 1e-6
    netf = fit(torch.tensor((Ff[~vm] - muf) / sdf), ty, Ff.shape[1], dev, 96)

    def p2f(F):
        with torch.no_grad():
            return torch.sigmoid(netf(torch.tensor(((F - muf) / sdf).astype(np.float32)))).squeeze(1).numpy()
    sweep2f, thr2f, ok2f = pick(y[vm].astype(int), p2f(Ff[vm]))
    # ---- suite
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
    Fs = feats(Xs, board_ctx(Xs, su["g"], ncs))
    pred = {"rule": rule(Xs), "model_v1": (p1(Xs) >= thr1).astype(int), "model_v2": (p2(Fs) >= thr2).astype(int)}
    Fsf = feats(Xs, board_ctx(Xs, su["g"], ncs), ALL)
    pred["model_v2f_all17_ctx"] = (p2f(Fsf) >= thr2f).astype(int)
    pred["model_v1_step1_thr"] = (p1(Xs) >= ck["thr"]).astype(int)
    out = {"informational": True, "val_rule": "highest precision with recall>=.6 on the 15% validation boards",
           "v1": {"threshold": thr1, "recall_floor_met": ok1, "sweep": sweep1},
           "v2f": {"threshold": thr2f, "recall_floor_met": ok2f, "sweep": sweep2f},
           "v2": {"threshold": thr2, "recall_floor_met": ok2, "sweep": sweep2, "width": 96,
                  "features": ["d_ss", "d_ee", "d_min_sum", "cos_angle", "len_ratio", "len_a", "len_b", "perp_off",
                               "proj_overlap", "dmin_over_median_len", "pair_rank", "log_nconn"]}}
    for tag, m in (("all_dev_v2", in_dev), ("large_dev_v2", in_dev & large)):
        out[tag] = {k: prf(ys[m], v[m]) for k, v in pred.items()}
    (GM / "step2.json").write_text(json.dumps(out, indent=1))
    torch.save({"state": net.state_dict(), "mu": mu, "sd": sd, "thr": thr2, "width": 96, "state_f": netf.state_dict(), "mu_f": muf, "sd_f": sdf, "thr_f": thr2f,
                "v1_thr_val": thr1}, GM / "model_v2.pt")
    for tag in ("all_dev_v2", "large_dev_v2"):
        print(tag, {k: (v["precision"], v["recall"], v["f1"]) for k, v in out[tag].items()})
    print("thr v1", thr1, ok1, "v2", thr2, ok2, "v2f", thr2f, ok2f)


def export_npz():
    """model_v2.pt -> model_v2.npz (numpy only, so router code needs no torch)."""
    ck = torch.load(GM / "model_v2.pt", weights_only=False)
    sd = ck["state"]
    arr = {}
    for i in (0, 2, 4):
        arr["w%d" % i] = sd["%d.weight" % i].numpy()
        arr["b%d" % i] = sd["%d.bias" % i].numpy()
    np.savez(GM / "model_v2.npz", mu=ck["mu"], sd=ck["sd"], thr=np.float64(ck["thr"]), **arr)


if __name__ == "__main__":
    main()
    export_npz()
