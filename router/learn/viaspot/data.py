"""E125 step 1: designer via-spot data set + plain-rule baselines. No router default changes.

For each board (the E122/E123 setup: a densest 20 mm window and an 8% net pick are stripped, Episode rebuilds the finisher
grid) and each connection whose designer path has vias: the E123 search box (band G._band, as e123_plain.free_cells), the free
via cells in it (Field.free_via_cells, the legality test of the search) and the designer's via cell as the positive.
Per connection we store ONE multi-layer raster crop (box + MARGIN cells; per copper layer: other-net copper, own-net copper;
plus the via-blocked map) and the free cells in crop coordinates; a 32x32 patch around any cell is cut from the crop at
train time (router/learn/viaspot/train.py), so the data is not 9 KB x 15k cells per box.

usage: uv run python -m router.learn.viaspot.data run [workers=24] [cap_s=240] [max_boards]
       uv run python -m router.learn.viaspot.data agg     (writes runs/builder/e125/data/summary.json)
Split: runs/builder/e076/splits.json "train" authors (train) and "val" authors (held-out; disjoint authors).
"""
import json
import math
import os
import re
import sys
import tempfile
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
sys.path.insert(0, "scripts")
from router.learn.restore import env as E  # noqa: E402
from router.finish import grouped_vias as G  # noqa: E402

OUT = Path("runs/builder/e125/data")
SPL = json.load(open("runs/builder/e076/splits.json"))
NLMAX = 4          # copper layers kept (extra layers dropped; boards with more are rare)
MARGIN = 16        # crop margin around the box, cells
CH = 2 * NLMAX + 1
MAXCONN = 60       # connections per episode


def design_vias(path):
    return [(s[1], s[2]) for s in reversed(path) if s[0] == "via"]


def box_cells(F, k, p, q, band):
    """E123 box (e123_plain.free_cells): free via cells within band of the p-q segment."""
    g = F.g
    x0, x1 = min(p[0], q[0]) - band, max(p[0], q[0]) + band
    y0, y1 = min(p[1], q[1]) - band, max(p[1], q[1]) + band
    (cy0, cx0), (cy1, cx1) = g.cell(x0, y0), g.cell(x1, y1)
    ys, xs = np.nonzero(F.free_via_cells(k, (cy0, cy1, cx0, cx1)))
    X_ = g.x0 + (xs + cx0) * g.g
    Y_ = g.y0 + (ys + cy0) * g.g
    L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1e-9
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    t = (X_ - p[0]) * ux + (Y_ - p[1]) * uy
    d = np.abs(-(X_ - p[0]) * uy + (Y_ - p[1]) * ux)
    sel = (d <= band) & (t >= -band) & (t <= L + band)
    return (cy0, cy1, cx0, cx1), ys[sel] + cy0, xs[sel] + cx0, X_[sel], Y_[sel], d[sel]


def crop(F, k, win):
    g = F.g
    cy0, cy1, cx0, cx1 = win
    y0, y1 = max(0, cy0 - MARGIN), min(g.H, cy1 + MARGIN + 1)
    x0, x1 = max(0, cx0 - MARGIN), min(g.W, cx1 + MARGIN + 1)
    arr = np.zeros((CH, y1 - y0, x1 - x0), np.uint8)
    for L in range(min(F.nl, NLMAX)):
        v = g.full[L][y0:y1, x0:x1]
        arr[2 * L] = (v != 0) & (v != k)
        arr[2 * L + 1] = v == k
    v = g.vfull[y0:y1, x0:x1]
    arr[2 * NLMAX] = (v != 0) & (v != k)
    return arr, y0, x0


def bits(ls):
    return sum(1 << L for L in ls if L < NLMAX)


def work(args):
    bid, cap = args
    import e122_gate as X  # noqa: E402
    t0 = time.time()
    res = {"board": bid, "author": SPL["author_of"].get(bid), "split": "train" if bid in SPL["train"] else "heldout",
           "boxes": 0, "pos": 0, "cells": [], "ranks": []}
    arrays, meta = {}, []
    try:
        for mode in ("window", "ratio"):
            with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
                ep = E.Episode(bid, td, window=20.0 if mode == "window" else None)
                F, g = ep.F, ep.F.g
                n = 0
                for c in ep.conns:
                    if time.time() - t0 > cap or n >= MAXCONN:
                        break
                    n += 1
                    path = X.designer_path(ep.design_b, c.k, c.a, c.b, None)
                    vias = design_vias(path) if path else []
                    if not vias:
                        continue
                    band = G._band(c)
                    win, gy, gx, X_, Y_, ra = box_cells(F, c.k, c.a, c.b, band)
                    if len(X_) == 0:
                        continue
                    rb = np.minimum(np.hypot(X_ - c.a[0], Y_ - c.a[1]), np.hypot(X_ - c.b[0], Y_ - c.b[1]))
                    started = False
                    for v in vias:
                        dd = np.hypot(X_ - v[0], Y_ - v[1])
                        j = int(np.argmin(dd))
                        if dd[j] > g.g * 1.01:
                            continue
                        if not started:
                            started = True
                            arr, oy, ox = crop(F, c.k, win)
                            i = len(meta)
                            arrays[f"crop{i}"] = arr
                            arrays[f"cells{i}"] = np.stack([gy - oy, gx - ox], 1).astype(np.int16)
                            meta.append({"mode": mode, "k": c.k, "a": list(c.a), "b": list(c.b), "la": bits(c.la),
                                         "lb": bits(c.lb), "pitch": g.g, "gx0": float(g.x0), "gy0": float(g.y0), "nl": F.nl, "origin": [oy, ox],
                                         "n_cells": len(X_), "band": band, "len": c.len, "nvias": len(vias), "pos": []})
                            res["boxes"] += 1
                            res["cells"].append(len(X_))
                        meta[-1]["pos"].append(j)
                        res["ranks"].append({"a": int((ra < ra[j]).sum()) + 1, "b": int((rb < rb[j]).sum()) + 1,
                                             "n": len(X_), "nvias": len(vias)})
                        res["pos"] += 1
        res["meta_n"] = len(meta)
        if meta:
            OUT.mkdir(parents=True, exist_ok=True)
            tag = re.sub(r"[^\w.-]", "_", bid)
            np.savez_compressed(OUT / f"{res['split']}_{tag}.npz", meta=np.array(json.dumps(meta)), **arrays)
    except Exception as e:  # noqa: BLE001
        import traceback
        res["error"] = repr(e)[:300] + traceback.format_exc()[-300:]
    res["seconds"] = round(time.time() - t0, 1)
    (OUT / "boards").mkdir(parents=True, exist_ok=True)
    (OUT / "boards" / (re.sub(r"[^\w.-]", "_", bid) + ".json")).write_text(json.dumps(res, default=str))
    return res


def board_list():
    out = []
    for split in ("train", "val"):
        for bid in SPL[split]:
            raw, unr = E.paths(bid)
            if raw.exists() and unr.exists() and 30_000 < raw.stat().st_size < 900_000:
                out.append(bid)
    return out


def run():
    wk = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    cap = float(sys.argv[3]) if len(sys.argv) > 3 else 240.0
    bs = board_list()
    if len(sys.argv) > 4:
        bs = bs[:: int(sys.argv[4])]   # a stride, for smoke tests
    with Pool(wk, maxtasksperchild=1) as pool:
        for r in pool.imap_unordered(work, [(b, cap) for b in bs]):
            print(r["board"][:40], r["boxes"], r["pos"], r.get("error", "")[:100], r.get("seconds"), flush=True)


def med(v):
    v = sorted(v)
    return v[len(v) // 2] if v else None


def agg():
    rows = [json.load(open(p)) for p in sorted((OUT / "boards").glob("*.json"))]
    out = {"boards_run": len(rows), "errors": sum(1 for r in rows if r.get("error"))}
    for sp in ("train", "heldout"):
        rs = [r for r in rows if r["split"] == sp and r["pos"]]
        rk = [x for r in rs for x in r["ranks"]]
        cells = [c for r in rs for c in r["cells"]]
        d = {"boards": len(rs), "authors": len({r["author"] for r in rs}), "boxes": sum(r["boxes"] for r in rs),
             "positives": sum(r["pos"] for r in rs), "median_cells_per_box": med(cells),
             "mean_cells_per_box": round(sum(cells) / max(1, len(cells)))}
        for rule in ("a", "b"):
            v = [x[rule] for x in rk]
            d[f"rule_{rule}"] = {"median_rank": med(v), "top40": round(sum(1 for x in v if x <= 40) / max(1, len(v)), 3),
                                 "top200": round(sum(1 for x in v if x <= 200) / max(1, len(v)), 3),
                                 "median_rank_frac": round(med([x[rule] / x["n"] for x in rk]) or 0, 3)}
        d["single_via_positives"] = sum(1 for x in rk if x["nvias"] == 1)
        out[sp] = d
    json.dump(out, open(OUT / "summary.json", "w"), indent=1)
    print(json.dumps(out)[:1800])


if __name__ == "__main__":
    (agg if sys.argv[1:2] == ["agg"] else run)()
