"""E357 step 2: corridor sites (axis x lateral offsets), plain rules vs listwise linear / MLP ranker. Informational.
usage: e357_corr.py [workers] [maxlat]"""
import json, math, sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, "scripts")
sys.path.insert(0, ".")
import e357_sites as S

E = S.E
OUT = S.OUT
VIA, GAP = S.VIA, S.GAP
MAXLAT = 6
PERP = np.arange(-4, 4.01, 0.25)  # across the bundle, centre index 16


def runs_at(free2d):  # free2d: sites x len(PERP); contiguous free run length around centre
    c = len(PERP) // 2
    n = free2d.shape[0]
    out = np.zeros(n)
    for i in range(n):
        f = free2d[i]
        if not f[c]:
            continue
        a = c
        while a > 0 and f[a - 1]:
            a -= 1
        b = c
        while b < len(f) - 1 and f[b + 1]:
            b += 1
        out[i] = (b - a) * 0.25
    return out


def board_sites(arg):
    n, maxlat = arg
    try:
        _, rows = E.one(n)
        if isinstance(rows, dict) or not rows:
            return n, []
        A = sys.modules["autopsy"]
        raw = A.parse_board(Path("runs/fixtures/%s/raw.kicad_pcb" % n))
        nets = raw["nets"]
        out = []
        for r in rows:
            mine = set(r["nets"])
            obs = []
            for p in raw["pads"]:
                if p[7] and nets[p[7]] in mine:
                    continue
                obs.append((p[0], p[1], p[0], p[1], max(p[2], p[3]) / 2, 2))
            for t in raw["tracks"]:
                if t[6] and nets[t[6]] in mine:
                    continue
                obs.append((t[0], t[1], t[2], t[3], t[4] / 2, 0 if t[5] == 0 else 1))
            for v in raw["vias"]:
                if v[4] and nets[v[4]] in mine:
                    continue
                obs.append((v[0], v[1], v[0], v[1], v[2] / 2, 2))
            O = np.array(obs) if obs else np.zeros((0, 6))
            ca, cb = r["ca"], r["cb"]
            L = math.hypot(cb[0] - ca[0], cb[1] - ca[1])
            ux, uy = (cb[0] - ca[0]) / L, (cb[1] - ca[1]) / L
            need = (r["wires"] - 1) * r["pit"] + VIA + GAP
            lats = list(range(-maxlat, maxlat + 1, 2))
            sites = []
            for k in range(int(L) + 1):
                t = min(float(k), L)
                ax0, ay0 = ca[0] + ux * t, ca[1] + uy * t
                near = O
                if len(O):
                    m = (np.maximum(O[:, 0], O[:, 2]) > ax0 - 20) & (np.minimum(O[:, 0], O[:, 2]) < ax0 + 20) & \
                        (np.maximum(O[:, 1], O[:, 3]) > ay0 - 20) & (np.minimum(O[:, 1], O[:, 3]) < ay0 + 20)
                    near = O[m]
                # centre points of all lateral sites; perpendicular samples
                cxs = np.array([ax0 - uy * l for l in lats])
                cys = np.array([ay0 + ux * l for l in lats])
                PX = (cxs[:, None] - uy * PERP[None, :])  # L x P  (perp direction = (-uy, ux))
                PY = (cys[:, None] + ux * PERP[None, :])
                wid = {}
                clr = np.full(len(lats), 5.0)
                for lc, lab in ((None, "all"), (0, "top"), (1, "bot")):
                    Sx = near if lc is None else near[np.isin(near[:, 5], (lc, 2))]
                    free = np.ones(PX.shape, bool)
                    if len(Sx):
                        ax, ay, bx, by, rad = (Sx[:, i][None, None, :] for i in range(5))
                        px, py = PX[:, :, None], PY[:, :, None]
                        dx, dy = bx - ax, by - ay
                        den = dx * dx + dy * dy
                        u = np.where(den > 0, ((px - ax) * dx + (py - ay) * dy) / np.where(den > 0, den, 1), 0).clip(0, 1)
                        d = np.hypot(px - (ax + u * dx), py - (ay + u * dy)) - rad
                        free = (d > VIA / 2 + GAP).all(2)
                        if lc is None:
                            clr = np.minimum(5.0, d[:, len(PERP) // 2, :].min(1))
                    wid[lab] = runs_at(free)
                for i, l in enumerate(lats):
                    cx, cy = float(cxs[i]), float(cys[i])
                    dens = 0
                    pf = 0
                    if len(near):
                        dd = np.hypot(near[:, 0] - cx, near[:, 1] - cy)
                        dens = int((dd < 3).sum())
                        pf = int(((near[:, 5] == 2) & (dd < need / 2 + 1)).any())
                    sites.append({"t": round(t, 1), "d_pin": round(min(t, L - t), 1), "share": round(min(t, L - t) / L, 3),
                                  "lat": l, "pad_field": pf, "room": int(wid["all"][i] >= need), "need": round(need, 2),
                                  "w_all": float(wid["all"][i]), "w_top": float(wid["top"][i]), "w_bot": float(wid["bot"][i]),
                                  "clr": round(float(clr[i]), 2), "dens": dens, "L": round(L, 1),
                                  "x": round(cx, 2), "y": round(cy, 2)})
            out.append({"board": n, "at": r["at"], "nvias": r["nvias"], "wires": r["wires"], "len": r["len"], "sites": sites})
        return n, out
    except Exception as e:
        return n, {"error": repr(e)[:200]}


def hit(r, s):
    return math.hypot(s["x"] - r["at"][0], s["y"] - r["at"][1]) <= 3.0


def pick(sites, rule):
    key = lambda s: (s["d_pin"], abs(s["lat"]), s["t"])
    if rule == "R1":
        return min(sites, key=key)
    if rule == "R2":
        ok = [s for s in sites if s["room"]]
        if ok:
            return min(ok, key=key)
    return min(sites, key=lambda s: (-s["w_all"], ) + key(s))


FN = ["d_pin", "share", "alat", "pad_field", "room", "need", "w_all", "w_top", "w_bot", "clr", "dens", "L", "wneed", "w_min"]


def feat(s):
    return [s["d_pin"], s["share"], abs(s["lat"]), s["pad_field"], s["room"], s["need"], s["w_all"], s["w_top"], s["w_bot"],
            s["clr"], s["dens"], s["L"], s["w_all"] / s["need"], min(s["w_top"], s["w_bot"])]


def build(rows):
    X, Y, idx = [], [], []
    for r in rows:
        X.append(np.array([feat(s) for s in r["sites"]], np.float32))
        Y.append(np.array([hit(r, s) for s in r["sites"]], bool))
    return X, Y


def train(Xs, Ys, kind, seed=0, epochs=150):
    import torch
    torch.manual_seed(seed)
    d = Xs[0].shape[1]
    net = torch.nn.Linear(d, 1) if kind == "lin" else torch.nn.Sequential(
        torch.nn.Linear(d, 16), torch.nn.ReLU(), torch.nn.Linear(16, 1))
    opt = torch.optim.Adam(net.parameters(), lr=0.03, weight_decay=1e-3 if kind == "lin" else 1e-2)
    keep = [i for i, y in enumerate(Ys) if y.any()]
    T = [(torch.tensor(Xs[i]), torch.tensor(Ys[i])) for i in keep]
    for ep in range(epochs):
        opt.zero_grad()
        loss = 0
        for x, y in T:
            sc = net(x).squeeze(1)
            loss = loss - (torch.logsumexp(sc[y], 0) - torch.logsumexp(sc, 0))
        (loss / len(T)).backward()
        opt.step()
    return net


def score_model(net, Xs, Ys):
    import torch
    h = 0
    with torch.no_grad():
        for x, y in zip(Xs, Ys):
            h += bool(y[int(net(torch.tensor(x)).squeeze(1).argmax())])
    return h / max(1, len(Xs))


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    maxlat = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    OUT.mkdir(parents=True, exist_ok=True)
    lay = {json.loads(l)["board"] for l in open("runs/builder/e346/lay/rows.jsonl") if l.strip()}
    sp = json.load(open("runs/builder/e076/splits.json"))
    names = sorted({n for k in ("train", "val") for n in sp[k]} | lay)
    names = [n for n in names if Path("runs/fixtures/%s/raw.kicad_pcb" % n).exists() and (E.PC / n / "unrouted.kicad_pcb").exists()]
    with ProcessPoolExecutor(workers) as ex:
        res = dict(ex.map(board_sites, [(n, maxlat) for n in names], chunksize=2))
    rows = [r for v in res.values() if isinstance(v, list) for r in v]
    errs = [v["error"] for v in res.values() if isinstance(v, dict)]
    bs = sorted({r["board"] for r in rows})
    fold = {b: i % 5 for i, b in enumerate(bs)}
    L = ["rows %d on %d boards (errors %d); corridor +-%d mm step 2, every 1 mm; hit = site within 3 mm of row centre; avg sites/row %.0f" % (
        len(rows), len(bs), len(errs), maxlat, np.mean([len(r["sites"]) for r in rows]))]
    if errs:
        L.append("first error: " + errs[0])
    orc = sum(any(hit(r, s) for s in r["sites"]) for r in rows) / len(rows)
    L.append("oracle (any site within 3 mm): %.2f" % orc)
    if orc < 0.8 and maxlat == 6:
        print("oracle %.2f < .80: widening to 10" % orc)
        sys.argv = [sys.argv[0], str(workers), "10"]
        return main()
    lr = [r for r in rows if r["board"] in lay]
    best = (0, "")
    for rule, nm in (("R1", "nearest pins"), ("R2", "first with room"), ("R3", "widest")):
        sc = lambda rs: sum(hit(r, pick(r["sites"], rule)) for r in rs) / max(1, len(rs))
        fo = [sc([r for r in rows if fold[r["board"]] == k]) for k in range(5)]
        L.append("%s %s: pooled %.2f lay %.2f folds %s" % (rule, nm, sc(rows), sc(lr), " ".join("%.2f" % v for v in fo)))
        best = max(best, (min(sc(rows), sc(lr)), rule))
    # models: 5 board folds; held-out pick per row; standardise on train
    mres = {}
    for kind in ("lin", "mlp"):
        held = {}  # row index -> hit
        trs = []
        fol_ho = []
        for k in range(5):
            tr = [r for r in rows if fold[r["board"]] != k]
            te = [r for r in rows if fold[r["board"]] == k]
            Xt, Yt = build(tr)
            Xe, Ye = build(te)
            allx = np.concatenate(Xt)
            mu, sd = allx.mean(0), allx.std(0) + 1e-6
            Xt = [(x - mu) / sd for x in Xt]
            Xe = [(x - mu) / sd for x in Xe]
            net = train(Xt, Yt, kind)
            trs.append(score_model(net, Xt, Yt))
            fol_ho.append(score_model(net, Xe, Ye))
            import torch
            with torch.no_grad():
                for r, x, y in zip(te, Xe, Ye):
                    held[id(r)] = bool(y[int(net(torch.tensor(x)).squeeze(1).argmax())])
        pooled = np.mean([held[id(r)] for r in rows])
        layh = np.mean([held[id(r)] for r in lr])
        mres[kind] = (pooled, layh)
        L.append("MODEL %s: held-out pooled %.2f lay %.2f folds %s | train %s" % (
            kind, pooled, layh, " ".join("%.2f" % v for v in fol_ho), " ".join("%.2f" % v for v in trs)))
        best_m = (min(pooled, layh), kind)
        if best_m > best and kind:
            pass
    bm = max((min(v), k) for k, v in mres.items())
    L.append("best rule %s min(pooled,lay) %.2f; best model %s %.2f; model beats rule by %+.2f (needs >= +.10)" % (
        best[1], best[0], bm[1], bm[0], bm[0] - best[0]))
    top = max(best[0], bm[0] if bm[0] - best[0] >= 0.10 else 0)
    L.append("GO/NO-GO: %s (best usable %.2f vs .60 on pooled AND lay)" % ("GO" if top >= 0.60 else "NO-GO", top))
    L += ["MODEL CARD (E357 step 2)",
          "predicts: which candidate site (1 mm along the run x lateral -%d..+%d mm step 2) holds the designer's via row (within 3 mm)" % (maxlat, maxlat),
          "from: pin distance, lateral offset, free width across the bundle (all/top/bottom), clearance, local density, pad field; no designer path",
          "data: %d rows, %d boards, 5 board folds; trained on 4 folds, scored on the 5th; 17 lay boards reported alone" % (len(rows), len(bs)),
          "baseline: best plain rule (R1 nearest pins / R2 first with room / R3 widest) %.2f; train vs held-out above" % best[0],
          "why it falls short if it does: oracle only %.2f; rows ~%d per fold, designer sites chosen by routing context (other buses, plane layers) not in features" % (orc, len(rows) // 5)]
    (OUT / "step2.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
