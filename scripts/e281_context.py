"""E280 step1: three via/layer labels on designer boards vs plain rules vs per-bin majority baseline.
usage: e280_labels.py [workers] -> runs/builder/e281/rows.json, s1.md   (informational)"""
import importlib.util, json, math, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, ".")
OUT = Path("runs/builder/e281")
HELD = ["karabas-nano_karabas-nano-revB", "srambo_1_srambo_1"]
HELD_PREFIX = ["Aleste"]


def one(n):
    try:
        spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
        A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
        inp = Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb"
        bi = A.parse_board(inp)
        found = A.find_bundles(bi, str(inp), A.ratsnest(bi, max_pads=5000))
        if not found:
            return n, {"pin": [], "layer": [], "group": []}
        raw = A.parse_board(Path("runs/fixtures/%s/raw.kicad_pcb" % n))
        nets = raw["nets"]
        vias_by = {}
        for v in raw["vias"]:
            if v[4]:
                vias_by.setdefault(nets[v[4]], []).append((v[0], v[1]))
        segs = {}
        for t in raw["tracks"]:
            if t[6]:
                segs.setdefault(nets[t[6]], []).append(t)
        padl = {}
        for p in bi["pads"]:
            m = p[6]
            if m and m & (m - 1) == 0:
                padl[(round(p[0], 2), round(p[1], 2))] = m.bit_length() - 1
        nl = len(raw["layers"])
        bl = []
        for b in found:
            if len(b["ends_a"]) >= 3 and len(b["nets"]) == len(b["ends_a"]):
                w_ = len(b["ends_a"]); e1, e2 = b["ends_a"], b["ends_b"]
                bl.append((b, (sum(p[0] for p in e1) / w_, sum(p[1] for p in e1) / w_), (sum(p[0] for p in e2) / w_, sum(p[1] for p in e2) / w_)))
        def cross(p, q, r, s_):
            d = lambda a, b_, c: (b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0])
            return d(p, q, r) * d(p, q, s_) < 0 and d(r, s_, p) * d(r, s_, q) < 0
        zl = {}
        for z in bi["zones"]:
            zl.setdefault(z[0], set()).add(z[1])
        bnets = bi["nets"]
        P, Ly, G = [], [], []
        for b in found:
            ea, eb, bn = b["ends_a"], b["ends_b"], b["nets"]
            w = len(ea)
            if w < 3 or len(bn) != w:
                continue
            ctr = lambda e: (sum(p[0] for p in e) / w, sum(p[1] for p in e) / w)
            ca, cb = ctr(ea), ctr(eb)
            L = math.hypot(cb[0] - ca[0], cb[1] - ca[1])
            nx = sum(1 for (b2, c1, c2) in bl if b2 is not b and cross(ca, cb, c1, c2))
            xs_ = [p[0] for p in ea + eb]; ys_ = [p[1] for p in ea + eb]
            bx0, bx1, by0, by1 = min(xs_) - 1, max(xs_) + 1, min(ys_) - 1, max(ys_) + 1
            area = max(1.0, (bx1 - bx0) * (by1 - by0)); mine = set(bn)
            pc = [0] * 4; pa_ = [0.0] * 4
            for p in bi["pads"]:
                if bx0 <= p[0] <= bx1 and by0 <= p[1] <= by1 and not (p[7] < len(bnets) and bnets[p[7]] in mine):
                    for l in range(min(nl, 4)):
                        if p[6] >> l & 1:
                            pc[l] += 1; pa_[l] += p[2] * p[3]
            zf = [1.0 if l in zl else 0.0 for l in range(min(nl, 4))] + [0.0] * (4 - min(nl, 4))
            ctx = [nx, math.log1p(w), math.log1p(L), math.log1p(area), min(nl, 8)] + \
                  [math.log1p(c) for c in pc] + [min(1.0, a / area) for a in pa_] + zf
            wb = 3 if w >= 8 else 2 if w >= 5 else 1
            for side, (E, C, O) in enumerate(((ea, ca, cb), (eb, cb, ca))):
                ang = math.atan2(O[1] - C[1], O[0] - C[0])
                sd = int(((ang + math.pi) / (math.pi / 2)) + 0.5) % 4
                pitch = b["pitch_a"] if side == 0 else b["pitch_b"]
                pb = 0 if pitch < 0.8 else 1 if pitch < 1.5 else 2
                for i, pt in enumerate(E):
                    vs = vias_by.get(bn[i], ())
                    y = int(any(math.hypot(v[0] - pt[0], v[1] - pt[1]) <= 3.0 for v in vs))
                    pl = padl.get((round(pt[0], 2), round(pt[1], 2)), -1)
                    P.append({"board": n, "y": y, "rule": 0, "x": ctx + [min(i, w - 1 - i), pitch],
                              "f": (min(i, w - 1 - i, 3), pb, wb, pl, sd)})
            # layer label
            xs = [p[0] for p in ea + eb]; ys = [p[1] for p in ea + eb]
            x0, x1, y0, y1 = min(xs) - 3, max(xs) + 3, min(ys) - 3, max(ys) + 3
            ln = Counter()
            for net in bn:
                for t in segs.get(net, ()):
                    if x0 <= t[0] <= x1 and y0 <= t[1] <= y1 and x0 <= t[2] <= x1 and y0 <= t[3] <= y1:
                        ln[t[5]] += math.hypot(t[2] - t[0], t[3] - t[1])
            pls = Counter(padl.get((round(p[0], 2), round(p[1], 2)), -1) for p in ea + eb)
            pl = pls.most_common(1)[0][0]
            lb = 0 if L < 10 else 1 if L < 30 else 2
            if ln and pl >= 0 and sum(ln.values()) > 2.0:
                top = ln.most_common(1)[0][0]
                Ly.append({"board": n, "y": int(top != pl), "rule": 0, "x": ctx + [pl], "f": (wb, lb, pl, min(nl, 4))})
            # group label
            nv = 0
            for net in bn:
                vs = vias_by.get(net, ())
                ok = False
                for v in vs:
                    for m2 in bn:
                        if m2 != net and any(math.hypot(v[0] - u[0], v[1] - u[1]) <= 2.0 for u in vias_by.get(m2, ())):
                            ok = True; break
                    if ok:
                        break
                nv += ok
            G.append({"board": n, "y": int(nv >= w / 2.0), "rule": 0, "x": ctx + [0 if b["order"] == "same" else 1], "f": (wb, lb, min(nl, 4), 0 if b["order"] == "same" else 1)})
        return n, {"pin": P, "layer": Ly, "group": G}
    except Exception as e:
        return n, {"error": str(e)[:200]}


def is_held(n):
    return n in HELD or any(n.startswith(p) for p in HELD_PREFIX)


def base_fit(rows):
    c = {}
    for r in rows:
        c.setdefault(r["f"], Counter())[r["y"]] += 1
    g = Counter(r["y"] for r in rows).most_common(1)[0][0] if rows else 0
    return {k: v.most_common(1)[0][0] for k, v in c.items()}, g


def err(rows, m, g):
    return sum(1 for r in rows if m.get(r["f"], g) != r["y"]) / max(1, len(rows))


def analyse(rows):
    tr = [r for r in rows if not is_held(r["board"])]
    he = [r for r in rows if is_held(r["board"])]
    boards = sorted({r["board"] for r in tr})
    fold = {b: i % 5 for i, b in enumerate(boards)}
    cvb = cvr = 0
    for k in range(5):
        a = [r for r in tr if fold[r["board"]] != k]; t = [r for r in tr if fold[r["board"]] == k]
        if not a or not t:
            continue
        m, g = base_fit(a)
        cvb += sum(1 for r in t if m.get(r["f"], g) != r["y"])
        cvr += sum(1 for r in t if r["rule"] != r["y"])
    m, g = base_fit(tr)
    # split test: bins holding both answers at 30-70%
    c = {}
    for r in rows:
        c.setdefault(r["f"], Counter())[r["y"]] += 1
    sp = sum(sum(v.values()) for v in c.values() if 0.3 <= v[1] / sum(v.values()) <= 0.7) / max(1, len(rows))
    n = max(1, len(tr))
    return {"n": len(rows), "n_train": len(tr), "n_held": len(he), "pos": round(sum(r["y"] for r in rows) / max(1, len(rows)), 3),
            "cv_rule": round(cvr / n, 3), "cv_base": round(cvb / n, 3),
            "held_rule": round(sum(1 for r in he if r["rule"] != r["y"]) / max(1, len(he)), 3),
            "held_base": round(err(he, m, g), 3), "split": round(sp, 3)}


def fit_pred(Xa, ya, Xt, kind):
    import torch
    torch.manual_seed(0)
    mu, sd = Xa.mean(0), Xa.std(0) + 1e-6
    A = torch.tensor((Xa - mu) / sd, dtype=torch.float32); T = torch.tensor((Xt - mu) / sd, dtype=torch.float32)
    y = torch.tensor(ya, dtype=torch.float32)
    d = A.shape[1]
    net = torch.nn.Linear(d, 1) if kind == "logit" else torch.nn.Sequential(torch.nn.Linear(d, 32), torch.nn.ReLU(), torch.nn.Linear(32, 16), torch.nn.ReLU(), torch.nn.Linear(16, 1))
    opt = torch.optim.Adam(net.parameters(), lr=0.01, weight_decay=1e-4)
    for _ in range(300):
        opt.zero_grad(); torch.nn.functional.binary_cross_entropy_with_logits(net(A).squeeze(1), y).backward(); opt.step()
    with torch.no_grad():
        return (net(T).squeeze(1) > 0).numpy().astype(int)


def study(rows):
    import numpy as np
    boards = sorted({r["board"] for r in rows}); fold = {b: i % 5 for i, b in enumerate(boards)}
    X = np.array([r["x"] for r in rows], float); y = np.array([r["y"] for r in rows]); fo = np.array([fold[r["board"]] for r in rows])
    err = {"rule": 0, "bin": 0, "logit": 0, "mlp": 0}; per = []
    for k in range(5):
        a = [i for i in range(len(rows)) if fo[i] != k]; t = [i for i in range(len(rows)) if fo[i] == k]
        if not t or not a:
            continue
        per.append(len(t))
        m, g = base_fit([rows[i] for i in a])
        err["rule"] += sum(1 for i in t if rows[i]["rule"] != y[i])
        err["bin"] += sum(1 for i in t if m.get(rows[i]["f"], g) != y[i])
        for kind in ("logit", "mlp"):
            if len(set(y[a])) < 2:
                err[kind] += sum(1 for i in t if y[i] != y[a][0]); continue
            err[kind] += int((fit_pred(X[a], y[a], X[t], kind) != y[t]).sum())
    n = len(rows)
    return n, per, round(float(y.mean()), 3), {k: round(v / n, 3) for k, v in err.items()}


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    sp = json.load(open("runs/builder/e076/splits.json"))
    names = [n for k in ("train", "val") for n in sp[k] if Path("runs/fixtures/%s/raw.kicad_pcb" % n).exists()
             and (Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb").exists()]
    for e in HELD:
        if e not in names:
            names.append(e)
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 16) as ex:
        res = dict(ex.map(one, names))
    bad = [n for n, r in res.items() if "error" in r]
    lines = ["# E281 step 1 (informational)", "boards %d (errors %d); all boards pooled, 5 folds by board; inputs pre-route only (no routed copper); keep-outs not parsed (pads, planes, crossings only)" % (len(names), len(bad)),
             "choice | labels | per fold | pos | err rule / binned / logistic / MLP | gain best vs rule"]
    win = []
    for key, nm in (("pin", "1 via<3mm of pin row"), ("layer", "2 bundle layer!=pad layer"), ("group", "3 layer change as group")):
        rows = [r for v in res.values() if "error" not in v for r in v[key]]
        n, per, pos, e = study(rows)
        best = min(e["bin"], e["logit"], e["mlp"]); g = (e["rule"] - best) / e["rule"] if e["rule"] else 0
        lines.append("%s | %d | %s | %.2f | %.3f / %.3f / %.3f / %.3f | %.0f%%" % (nm, n, "/".join(map(str, per)), pos, e["rule"], e["bin"], e["logit"], e["mlp"], 100 * g))
        if n >= 800 and g >= 0.2:
            win.append(nm)
    lines.append("DECISION: " + (", ".join(win) if win else "none") + " (needs a learner >=20% better than rule in board folds, >=800 labels)")
    (OUT / "s1.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    if bad:
        print("errors:", [res[b]["error"] for b in bad[:2]])
