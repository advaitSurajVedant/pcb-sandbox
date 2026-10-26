"""E141 step 2: linear + small graph net vs crossing count, board-level folds. Informational."""
import glob, json, math, os, re, sys, zlib, importlib.util
from collections import defaultdict
import numpy as np, torch
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); spec.loader.exec_module(ap)
rows = json.load(open("runs/builder/e141/table.json"))
by = defaultdict(list)
for r in rows:
    by[r["board"]].append(r)
inp = {}
for f in sorted(glob.glob("runs/autopsy/*/*/*.json")):
    try:
        d = json.load(open(f))
    except Exception:
        continue
    b = os.path.basename(f)[:-5]
    if b in by and os.path.exists(d.get("input", "")):
        inp.setdefault(b, d["input"])


def mst(pts):
    n = len(pts)
    if n < 2:
        return []
    best = {i: (math.dist(pts[0], pts[i]), 0) for i in range(1, n)}; out = []
    while best:
        j = min(best, key=lambda k: best[k][0]); _, i = best.pop(j); out.append((pts[i], pts[j]))
        for k in best:
            dd = math.dist(pts[j], pts[k])
            if dd < best[k][0]:
                best[k] = (dd, j)
    return out


def stem(n):
    s = re.sub(r"[\d_\-\[\]\(\)/+]+$", "", n.split("/")[-1])
    return s or n


def orient(ax, ay, bx, by_, cx, cy):
    return np.sign((bx - ax) * (cy - ay) - (by_ - ay) * (cx - ax))


data = {}
for b, rs in by.items():
    bb = ap.parse_board(inp[b]); bynet = defaultdict(list)
    for p in bb["pads"]:
        if p[7]:
            bynet[bb["nets"][p[7]]].append((p[0], p[1]))
    names = [r["net"] for r in rs]; ix = {n: i for i, n in enumerate(names)}
    E = []
    for n in names:
        pts = bynet.get(n, [])
        if 2 <= len(pts) <= 400:
            E += [(ix[n], a, c) for a, c in mst(pts)]
    N = len(names); A = np.zeros((N, N), np.float32)
    if 0 < len(E) < 6000:
        P = np.array([[e[1][0], e[1][1], e[2][0], e[2][1]] for e in E]); ids = np.array([e[0] for e in E])
        for i in range(len(E)):
            x1, y1, x2, y2 = P[i]
            h = np.nonzero((orient(x1, y1, x2, y2, P[:, 0], P[:, 1]) * orient(x1, y1, x2, y2, P[:, 2], P[:, 3]) < 0)
                           & (orient(P[:, 0], P[:, 1], P[:, 2], P[:, 3], x1, y1) * orient(P[:, 0], P[:, 1], P[:, 2], P[:, 3], x2, y2) < 0)
                           & (ids != ids[i]))[0]
            for j in h:
                A[ids[i], ids[j]] += 1
    st = [stem(n) for n in names]; gs = defaultdict(list)
    for i, s in enumerate(st):
        gs[s].append(i)
    gsize = np.array([len(gs[s]) if len(gs[s]) > 1 else 0 for s in st], np.float32)
    cross = np.array([r["cross"] for r in rs], np.float32)
    gcross = np.array([cross[gs[s]].sum() if len(gs[s]) > 1 else 0 for s in st], np.float32)
    pads = np.array([r["pads"] for r in rs], np.float32); ln = np.array([r["len_mm"] for r in rs], np.float32)
    pr = lambda v: np.argsort(np.argsort(v)) / max(1, len(v) - 1)
    X = np.stack([np.log1p(pads), np.log1p(ln), np.log1p(cross), np.log1p(gsize), np.log1p(gcross), pr(cross), pr(ln), pr(pads),
                  np.full(N, rs[0]["layers"] / 4, np.float32), np.full(N, math.log(N) / 6, np.float32)], 1).astype(np.float32)
    An = np.log1p(A); An = An / (An.sum(1, keepdims=True) + 1)
    data[b] = dict(X=X, A=An.astype(np.float32), y=np.array([r["label"] for r in rs], np.float32), cross=cross)


def recall(score, y):
    top = np.argsort(-y, kind="stable")[:10]; pred = set(np.argsort(-score, kind="stable")[:10].tolist())
    return len([t for t in top if t in pred]) / len(top)


def spear(a, b):
    if a.std() == 0 or b.std() == 0:
        return None
    ra = np.argsort(np.argsort(a)).astype(float); rb = np.argsort(np.argsort(b)).astype(float)
    return float(np.corrcoef(ra, rb)[0, 1])


class Net(torch.nn.Module):
    def __init__(s, d=10, h=24):
        super().__init__(); s.i = torch.nn.Linear(d, h); s.m1 = torch.nn.Linear(2 * h, h); s.m2 = torch.nn.Linear(2 * h, h)
        s.o = torch.nn.Linear(h + d, 1)

    def forward(s, X, A):
        h = torch.relu(s.i(X)); h = torch.relu(s.m1(torch.cat([h, A @ h], 1))); h = torch.relu(s.m2(torch.cat([h, A @ h], 1)))
        return s.o(torch.cat([h, X], 1)).squeeze(1)


def fit_net(tr, seed):
    torch.manual_seed(seed); m = Net(); opt = torch.optim.Adam(m.parameters(), 2e-3, weight_decay=1e-3)
    T = [(torch.tensor(data[b]["X"]), torch.tensor(data[b]["A"]), torch.log1p(torch.tensor(data[b]["y"]))) for b in tr]
    for ep in range(150):
        for X, A, y in T:
            opt.zero_grad(); l = torch.nn.functional.mse_loss(m(X, A), y); l.backward(); opt.step()
    return m


def fit_lin(tr):
    X = np.concatenate([data[b]["X"] for b in tr]); y = np.log1p(np.concatenate([data[b]["y"] for b in tr]))
    X1 = np.c_[X, np.ones(len(X))]
    return np.linalg.solve(X1.T @ X1 + 1e-1 * np.eye(X1.shape[1]), X1.T @ y)


def evalfold(test):
    tr = [b for b in data if b not in test]; w = fit_lin(tr); ms = [fit_net(tr, s) for s in range(3)]
    out = {"crossing": [], "linear": [], "net": []}
    for b in test:
        d = data[b]; y = d["y"]
        with torch.no_grad():
            sn = np.mean([m(torch.tensor(d["X"]), torch.tensor(d["A"])).numpy() for m in ms], 0)
        sl = np.c_[d["X"], np.ones(len(y))] @ w
        for k, s in (("crossing", d["cross"]), ("linear", sl), ("net", sn)):
            out[k].append((recall(s, y), spear(s, y)))
    return out


folds = {}
for k in range(3):
    test = [b for b in data if zlib.crc32(b.encode()) % 3 == k]; folds[k] = (len(test), evalfold(test))


def agg(o):
    return {k: {"recall": round(float(np.mean([r for r, _ in v])), 3),
                "spearman": round(float(np.mean([s for _, s in v if s is not None])), 3)} for k, v in o.items()}


res = {"folds": {k: {"boards": n, **agg(o)} for k, (n, o) in folds.items()}}
allv = {m: [x for k in folds for x in folds[k][1][m]] for m in ("crossing", "linear", "net")}
res["mean_over_boards_3fold"] = agg(allv)
res["mean_of_fold_means"] = {m: round(float(np.mean([res["folds"][k][m]["recall"] for k in res["folds"]])), 3) for m in allv}
json.dump(res, open("runs/builder/e141/s2.json", "w"), indent=1)
print(json.dumps({"mean_of_fold_means": res["mean_of_fold_means"],
                  "folds": {k: {m: v[m]["recall"] for m in allv} for k, v in res["folds"].items()},
                  "spearman_3fold": {m: v["spearman"] for m, v in res["mean_over_boards_3fold"].items()}}))
