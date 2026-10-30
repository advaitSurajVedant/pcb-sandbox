"""E228 step 1: which input channel carries the via-site model's held-out lead.
Same rows, variants: full | own-net zeroed | all copper zeroed (ch 0-7) | all incl. via-blocked map zeroed.
usage: uv run python -m router.learn.viaspot.e228_measure heldout|targets|md  -> runs/builder/e228/
"""
import glob
import json
import math
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
sys.path.insert(0, "scripts")
OUT = Path("runs/builder/e228")
OUT.mkdir(parents=True, exist_ok=True)
R = 1.0
VARS = ("full", "own0", "copper0", "all0")
KEYS = ("rule",) + VARS


def zero(arr, v):
    a = arr.copy()
    if v in ("own0", "copper0", "all0"):
        a[1:8:2] = 0
    if v in ("copper0", "all0"):
        a[0:8:2] = 0
    if v == "all0":
        a[8] = 0
    return a


def work_conn(args):
    f, i = args
    import torch
    from router.learn.viaspot import train as T
    from e206_offline import xy, base_idx
    torch.set_num_threads(1)
    net = T.Net()
    net.load_state_dict(torch.load("runs/builder/e125/viaspot.pt", map_location="cpu"))
    net.eval()
    z = np.load(f)
    m = json.loads(str(z["meta"]))[i]
    cells = z[f"cells{i}"]
    px, py = xy(m, cells)
    pos = m["pos"]

    def near(q):
        return min(math.hypot(px[q] - px[p], py[q] - py[p]) for p in pos) <= R
    r = {"file": os.path.basename(f), "i": i, "conns": 1, "rule": int(near(base_idx(m, px, py)))}
    fe = T.feats(m, cells)
    for v in VARS:
        padt = T.prep(zero(z[f"crop{i}"], v), "cpu")
        sc = []
        with torch.no_grad():
            for s in range(0, len(cells), 4096):
                c = torch.from_numpy(cells[s:s + 4096].astype(np.int64))
                sc.append(net(T.patches(padt, c), torch.from_numpy(fe[s:s + 4096])).numpy())
        r[v] = int(near(int(np.argmax(np.concatenate(sc)))))
    return r


def heldout():
    fs = sorted(glob.glob("runs/builder/e125/data/heldout_*.npz"))
    tasks = [(f, i) for f in fs for i in range(len(json.loads(str(np.load(f)["meta"]))))]
    pp = OUT / "heldout_partial.json"
    rows = json.load(open(pp)) if pp.exists() else []
    rows = [r for r in rows if "i" in r]
    done = {(r["file"], r["i"]) for r in rows}
    todo = [t for t in tasks if (os.path.basename(t[0]), t[1]) not in done]
    with Pool(24) as p:
        for r in p.imap_unordered(work_conn, todo):
            rows.append(r)
            json.dump(rows, open(pp, "w"))
    if len(rows) < len(tasks):
        return
    json.dump(rows, open(OUT / "heldout.json", "w"))
    n = len(rows)
    print({k: round(sum(r[k] for r in rows) / n, 3) for k in KEYS}, n)


TARGETS = {"pcbench__kitspace_PSLab": "kitspace_PSLab",
           "pcbench__kitspace_120-channel-test-board": "kitspace_120-channel-test-board"}


def work_target(bid):
    import autopsy as A
    from router.finish import grouped_vias as G
    from router.learn.viaspot import chooser as C, data as D
    root = Path("runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2")
    d = json.load(open(root / (bid + ".json")))
    opens = [o for o in d["list"] if o["class"] == "via"]
    b = A.parse_board(d["routed"])
    rules = dict(A.board_rules(d["input"], None, routed=b))
    rules["clearance"] = G.effective_clearance(d["routed"], d["input"], rules["clearance"])
    nl = len(b["layers"])
    idx = {n: i for i, n in enumerate(b["nets"])}
    pads_of = {}
    for p in b["pads"]:
        if p[7]:
            pads_of.setdefault(p[7], []).append(p)
    raw = A.parse_board(f"runs/fixtures/{TARGETS[bid]}/raw.kicad_pcb")
    dv = {}
    for v in raw["vias"]:
        if v[4] is not None:
            dv.setdefault(raw["nets"][v[4]], []).append((v[0], v[1]))
    fields = {}
    res = {"board": bid, "via_opens": len(opens), "scored": 0, "rule": 0}
    res.update({v: 0 for v in VARS})
    orig = D.crop
    for o in opens:
        k = idx.get(o["net"])
        pa = A._pad_at(pads_of.get(k, ()), *o["a"])
        pb = A._pad_at(pads_of.get(k, ()), *o["b"])
        vs = dv.get(o["net"])
        if k is None or pa is None or pb is None or not vs:
            continue
        w = round(o["width"], 3)
        if w not in fields:
            fields[w] = G.Field(b, rules, w)
        F = fields[w]
        c = G.Conn(o, k, pa, pb, G.pad_layers(pa, nl), G.pad_layers(pb, nl))
        band = G._band(c)
        tops = {}
        try:
            _, gy, gx, X_, Y_, _ = D.box_cells(F, k, c.a, c.b, band)
            if len(X_) == 0:
                continue
            for v in VARS:
                def patched(F_, k_, win, v=v):
                    t = orig(F_, k_, win)
                    return zero(t[0], v), t[1], t[2]
                D.crop = patched
                t = C.chooser(F, k, c.a, c.b, band, 1, None, c)
                tops[v] = t[0] if t else None
        except Exception:  # noqa: BLE001
            continue
        finally:
            D.crop = orig
        if len(tops) < len(VARS) or any(t is None for t in tops.values()):
            continue
        mx, my = (c.a[0] + c.b[0]) / 2, (c.a[1] + c.b[1]) / 2
        j = int(np.argmin(np.hypot(X_ - mx, Y_ - my)))

        def hit(x, y):
            return int(min(math.hypot(x - v[0], y - v[1]) for v in vs) <= R)
        res["scored"] += 1
        res["rule"] += hit(X_[j], Y_[j])
        for v in VARS:
            res[v] += hit(tops[v][1], tops[v][2])
    return res


def targets():
    with Pool(2) as p:
        rows = p.map(work_target, list(TARGETS), chunksize=1)
    json.dump(rows, open(OUT / "targets.json", "w"), indent=1)
    print(json.dumps(rows))


def md():
    h = json.load(open(OUT / "heldout.json"))
    t = json.load(open(OUT / "targets.json"))

    def line(name, n, d):
        return f"| {name} | {n} | " + " | ".join(f"{d[v] / max(1, n):.1%}" for v in VARS) + f" | {d['rule'] / max(1, n):.1%} |"
    n = sum(r["conns"] for r in h)
    L = ["| case | rows | model full | own-net 0 | all copper 0 | all+via map 0 | rule |", "|---|---|---|---|---|---|---|",
         line("held-out designers' boards", n, {k: sum(r[k] for r in h) for k in KEYS})]
    tot = {k: 0 for k in KEYS}
    for r in t:
        L.append(line(r["board"].split("_", 1)[-1] + " (v40 route as other-net copper)", r["scored"], r))
        for k in tot:
            tot[k] += r[k]
    L.append(line("PSLab+120ch pooled", sum(r["scored"] for r in t), tot))
    (OUT / "step1.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"heldout": heldout, "targets": targets, "md": md}[sys.argv[1]]()
