"""E228 step 2: via-site model retrained with NO copper channels (pads, keep-outs, edge only).
Variants: nc = ch 0-7 (own/other-net copper per layer) zeroed, via-blocked map ch 8 kept; nc9 = ch 0-8 all zeroed.
usage (each call resumable; launch with tools/gpu-run, one per variant):
  uv run python -m router.learn.viaspot.e228_nc train nc [epochs=8]     -> runs/builder/e228/<var>/viaspot.pt
  uv run python -m router.learn.viaspot.e228_nc heldout nc               -> runs/builder/e228/<var>/heldout.json
  uv run python -m router.learn.viaspot.e228_nc targets nc               -> runs/builder/e228/<var>/targets.json
  uv run python -m router.learn.viaspot.e228_nc md                       -> runs/builder/e228/step2.md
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
VAR = sys.argv[2] if len(sys.argv) > 2 else "nc"
R = 1.0


def zero(arr, v=None):
    v = v or VAR
    a = arr.copy()
    a[0:8] = 0
    if v == "nc9":
        a[8] = 0
    return a


def train():
    from router.learn.viaspot import train as T
    orig = T.prep
    T.prep = lambda crop, dev: orig(zero(crop), dev)
    T.OUT = OUT / ("dry" if "--dry" in sys.argv else VAR)
    sys.argv = ["train"] + (sys.argv[3:] or ["8"])
    T.main()


def work_conn(args):
    f, i = args
    import torch
    from router.learn.viaspot import train as T
    from e206_offline import xy, base_idx
    torch.set_num_threads(1)
    net = T.Net()
    net.load_state_dict(torch.load(OUT / VAR / "viaspot.pt", map_location="cpu"))
    net.eval()
    z = np.load(f)
    m = json.loads(str(z["meta"]))[i]
    cells = z[f"cells{i}"]
    px, py = xy(m, cells)
    pos = m["pos"]

    def near(q):
        return min(math.hypot(px[q] - px[p], py[q] - py[p]) for p in pos) <= R
    fe = T.feats(m, cells)
    padt = T.prep(zero(z[f"crop{i}"]), "cpu")
    sc = []
    with torch.no_grad():
        for s in range(0, len(cells), 4096):
            c = torch.from_numpy(cells[s:s + 4096].astype(np.int64))
            sc.append(net(T.patches(padt, c), torch.from_numpy(fe[s:s + 4096])).numpy())
    return {"file": os.path.basename(f), "i": i, "conns": 1, "rule": int(near(base_idx(m, px, py))),
            "model": int(near(int(np.argmax(np.concatenate(sc)))))}


def heldout():
    fs = sorted(glob.glob("runs/builder/e125/data/heldout_*.npz"))
    tasks = [(f, i) for f in fs for i in range(len(json.loads(str(np.load(f)["meta"]))))]
    pp = OUT / VAR / "heldout_partial.json"
    rows = json.load(open(pp)) if pp.exists() else []
    done = {(r["file"], r["i"]) for r in rows}
    todo = [t for t in tasks if (os.path.basename(t[0]), t[1]) not in done]
    with Pool(8) as p:
        for r in p.imap_unordered(work_conn, todo):
            rows.append(r)
            json.dump(rows, open(pp, "w"))
    if len(rows) == len(tasks):
        json.dump(rows, open(OUT / VAR / "heldout.json", "w"))
    print(len(rows), len(tasks))


TARGETS = ["pcbench__kitspace_PSLab", "pcbench__kitspace_120-channel-test-board", "pcbench__Aleste-520EX_aleste"]


def work_target(bid):
    """Same rows as step 1 (v40 e14 via-cause opens); model sees zeroed copper; rule = free cell nearest the pad midpoint."""
    import autopsy as A
    from router.finish import grouped_vias as G
    from router.learn.viaspot import chooser as C, data as D
    C.MODEL = OUT / VAR / "viaspot.pt"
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
    raw = A.parse_board(f"runs/fixtures/{bid.split('pcbench__')[-1]}/raw.kicad_pcb")
    dv = {}
    for v in raw["vias"]:
        if v[4] is not None:
            dv.setdefault(raw["nets"][v[4]], []).append((v[0], v[1]))
    fields = {}
    res = {"board": bid, "via_opens": len(opens), "scored": 0, "rule": 0, "model": 0}
    orig = D.crop
    D.crop = lambda F_, k_, win: (lambda t: (zero(t[0]), t[1], t[2]))(orig(F_, k_, win))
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
        try:
            _, gy, gx, X_, Y_, _ = D.box_cells(F, k, c.a, c.b, band)
            if len(X_) == 0:
                continue
            t = C.chooser(F, k, c.a, c.b, band, 1, None, c)
        except Exception:  # noqa: BLE001
            continue
        if not t:
            continue
        mx, my = (c.a[0] + c.b[0]) / 2, (c.a[1] + c.b[1]) / 2
        j = int(np.argmin(np.hypot(X_ - mx, Y_ - my)))

        def hit(x, y):
            return int(min(math.hypot(x - v[0], y - v[1]) for v in vs) <= R)
        res["scored"] += 1
        res["rule"] += hit(X_[j], Y_[j])
        res["model"] += hit(t[0][1], t[0][2])
    return res


def targets():
    with Pool(len(TARGETS)) as p:
        rows = p.map(work_target, TARGETS, chunksize=1)
    json.dump(rows, open(OUT / VAR / "targets.json", "w"), indent=1)
    print(json.dumps(rows))


def md():
    L = ["| variant | case | rows | model | rule |", "|---|---|---|---|---|"]
    for v in ("nc", "nc9"):
        pj = OUT / v / "heldout.json"
        if pj.exists():
            h = json.load(open(pj))
            L.append(f"| {v} | held-out designers' boards | {len(h)} | {sum(r['model'] for r in h) / len(h):.1%} | "
                     f"{sum(r['rule'] for r in h) / len(h):.1%} |")
        pt = OUT / v / "targets.json"
        if pt.exists():
            t = json.load(open(pt))
            tot = {"board": "pooled", **{k: sum(x[k] for x in t) for k in ("scored", "rule", "model")}}
            for r in t + [tot]:
                n = max(1, r["scored"])
                L.append(f"| {v} | {r['board'].split('_', 1)[-1]} | {r['scored']} | {r['model'] / n:.1%} | {r['rule'] / n:.1%} |")
    (OUT / "step2.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"train": train, "heldout": heldout, "targets": targets, "md": md}[sys.argv[1]]()
