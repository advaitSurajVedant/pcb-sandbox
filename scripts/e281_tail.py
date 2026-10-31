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
