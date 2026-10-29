"""E206 step 2: offline hit rate of the via-site ranker (E125 viaspot.pt) against the plain pad-line-midpoint rule.

hit = the top site lies within 1.0 mm of a designer via of that connection (net, for the target boards).
usage: uv run python scripts/e206_offline.py boxes <train|heldout> [max_files]    -> runs/builder/e206/boxes_<split>.json
       uv run python scripts/e206_offline.py targets                              -> runs/builder/e206/targets.json
       uv run python scripts/e206_offline.py agg                                  -> runs/builder/e206/offline.json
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
OUT = Path("runs/builder/e206")
OUT.mkdir(parents=True, exist_ok=True)
R = 1.0
_NET = {}


def net():
    import torch
    from router.learn.viaspot import train as T
    if "n" not in _NET:
        torch.set_num_threads(1)
        n = T.Net()
        n.load_state_dict(torch.load("runs/builder/e125/viaspot.pt", map_location="cpu"))
        n.eval()
        _NET["n"] = n
    return _NET["n"]


def top1(m, padt, cells):
    import torch
    from router.learn.viaspot import train as T
    n = net()
    f = T.feats(m, cells)
    sc = []
    with torch.no_grad():
        for s in range(0, len(cells), 4096):
            c = torch.from_numpy(cells[s:s + 4096].astype(np.int64))
            sc.append(n(T.patches(padt, c), torch.from_numpy(f[s:s + 4096])).numpy())
    return int(np.argmax(np.concatenate(sc)))


def xy(m, cells):
    px = m["gx0"] + (cells[:, 1].astype(np.float64) + m["origin"][1]) * m["pitch"]
    py = m["gy0"] + (cells[:, 0].astype(np.float64) + m["origin"][0]) * m["pitch"]
    return px, py


def base_idx(m, px, py):
    mx, my = (m["a"][0] + m["b"][0]) / 2, (m["a"][1] + m["b"][1]) / 2
    return int(np.argmin(np.hypot(px - mx, py - my)))


def work_file(f):
    from router.learn.viaspot import train as T
    z = np.load(f)
    meta = json.loads(str(z["meta"]))
    r = {"file": os.path.basename(f), "conns": 0, "model": 0, "base": 0}
    for i, m in enumerate(meta):
        cells = z[f"cells{i}"]
        padt = T.prep(z[f"crop{i}"], "cpu")
        px, py = xy(m, cells)
        pos = m["pos"]
        j = top1(m, padt, cells)
        b = base_idx(m, px, py)
        near = lambda q: min(math.hypot(px[q] - px[p], py[q] - py[p]) for p in pos) <= R  # noqa: E731
        r["conns"] += 1
        r["model"] += int(near(j))
        r["base"] += int(near(b))
    return r


def boxes(split, maxf):
    fs = sorted(glob.glob(f"runs/builder/e125/data/{split}_*.npz"))
    if maxf:
        fs = fs[:: max(1, len(fs) // maxf)][:maxf]
    with Pool(30) as p:
        rows = p.map(work_file, fs, chunksize=1)
    json.dump(rows, open(OUT / f"boxes_{split}.json", "w"))
    print(split, len(rows), sum(r["conns"] for r in rows))


TARGETS = {"pcbench__kitspace_PSLab": "kitspace_PSLab", "pcbench__kitspace_120-channel-test-board": "kitspace_120-channel-test-board",
           "pcbench__Aleste-520EX_aleste": "Aleste-520EX_aleste"}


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
    res = {"board": bid, "via_opens": len(opens), "scored": 0, "model": 0, "base": 0, "skipped": 0}
    for o in opens:
        k = idx.get(o["net"])
        pa = A._pad_at(pads_of.get(k, ()), *o["a"])
        pb = A._pad_at(pads_of.get(k, ()), *o["b"])
        vs = dv.get(o["net"])
        if k is None or pa is None or pb is None or not vs:
            res["skipped"] += 1
            continue
        w = round(o["width"], 3)
        if w not in fields:
            fields[w] = G.Field(b, rules, w)
        F = fields[w]
        c = G.Conn(o, k, pa, pb, G.pad_layers(pa, nl), G.pad_layers(pb, nl))
        band = G._band(c)
        try:
            top = C.chooser(F, k, c.a, c.b, band, 1, None, c)
            _, gy, gx, X_, Y_, _ = D.box_cells(F, k, c.a, c.b, band)
        except Exception:  # noqa: BLE001
            res["skipped"] += 1
            continue
        if not top or len(X_) == 0:
            res["skipped"] += 1
            continue
        mx, my = (c.a[0] + c.b[0]) / 2, (c.a[1] + c.b[1]) / 2
        j = int(np.argmin(np.hypot(X_ - mx, Y_ - my)))
        res["scored"] += 1
        res["model"] += int(min(math.hypot(top[0][1] - v[0], top[0][2] - v[1]) for v in vs) <= R)
        res["base"] += int(min(math.hypot(X_[j] - v[0], Y_[j] - v[1]) for v in vs) <= R)
    return res


def targets():
    with Pool(3) as p:
        rows = p.map(work_target, list(TARGETS), chunksize=1)
    json.dump(rows, open(OUT / "targets.json", "w"), indent=1)
    print(json.dumps(rows))


def agg():
    out = {"gate": "model >= 2x baseline and >= 30%", "within_mm": R}
    for sp in ("train", "heldout"):
        p = OUT / f"boxes_{sp}.json"
        if not p.exists():
            continue
        rows = json.load(open(p))
        rows = [r for r in rows if r["conns"]]
        n = sum(r["conns"] for r in rows)
        out[sp] = {"boards": len(rows), "conns": n, "model": round(sum(r["model"] for r in rows) / n, 3),
                   "baseline": round(sum(r["base"] for r in rows) / n, 3),
                   "per_board": {r["file"]: {"conns": r["conns"], "model": round(r["model"] / r["conns"], 3),
                                             "baseline": round(r["base"] / r["conns"], 3)} for r in rows}}
    if (OUT / "targets.json").exists():
        t = json.load(open(OUT / "targets.json"))
        out["targets"] = {r["board"]: {"via_opens": r["via_opens"], "scored": r["scored"], "skipped": r["skipped"],
                                       "model": round(r["model"] / max(1, r["scored"]), 3),
                                       "baseline": round(r["base"] / max(1, r["scored"]), 3)} for r in t}
    json.dump(out, open(OUT / "offline.json", "w"), indent=1)
    print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != "per_board"} if isinstance(v, dict) and "per_board" in v else v)
                      for k, v in out.items()})[:1500])


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "boxes":
        boxes(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0)
    elif a == "targets":
        targets()
    else:
        agg()
