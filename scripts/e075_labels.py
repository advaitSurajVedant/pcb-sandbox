"""E075 part 1: labels = tracks crossing each planner tile edge per layer, from stored routed boards.
Run: /usr/bin/python3 scripts/e075_labels.py   (needs pcbnew). One npz per (run, board) in runs/builder/e075/labels/.
Edge arrays: kind (0=E,1=S), layer, y, x, label, features (see FEATS).
"""
import glob
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pcbnew  # noqa: E402

from router.plan.extract import MM, extract  # noqa: E402
from router.plan.traffic import build_grid  # noqa: E402

OUT = "runs/builder/e075/labels"
FEATS = ["geom_cap", "pads_a", "pads_b", "blk_a", "blk_b", "free_line", "layer", "dist_edge_mm", "w", "clr", "kind"]


def one(args):
    path, name = args
    try:
        m = extract(path)
        g = build_grid(m)
        W, H, T, x0, y0 = g["W"], g["H"], g["T"], g["x0"], g["y0"]
        t, blk = g["t"], g["blk"]
        cE = np.zeros((2, H, W), np.int32)
        cS = np.zeros((2, H, W), np.int32)
        b = pcbnew.LoadBoard(path)
        for tr in b.GetTracks():
            if tr.GetClass() != "PCB_TRACK":
                continue
            l = 0 if tr.GetLayer() == pcbnew.F_Cu else (1 if tr.GetLayer() == pcbnew.B_Cu else None)
            if l is None:
                continue
            a, c = tr.GetStart(), tr.GetEnd()
            ax, ay, bx, by = a.x / MM - x0, a.y / MM - y0, c.x / MM - x0, c.y / MM - y0
            for (p, q, r, s_, arr, wd, ht) in ((ax, ay, bx, by, cE, W, H), (ay, ax, by, bx, cS, H, W)):
                # cross lines p = k*T (k=1..): arr index [l, row(q), k-1] for E; for S transposed
                lo, hi = min(p, r), max(p, r)
                k0, k1 = int(math.floor(lo / T)) + 1, int(math.floor(hi / T))
                if hi == r and hi == p:
                    continue
                for k in range(k0, k1 + 1):
                    if k < 1 or k > wd - 1 or not (lo < k * T <= hi):
                        continue
                    f = (k * T - p) / (r - p) if r != p else 0.0
                    qq = q + f * (s_ - q)
                    row = min(ht - 1, max(0, int(qq / T)))
                    if arr is cE:
                        arr[l, row, k - 1] += 1
                    else:
                        arr[l, k - 1, row] += 1
        pc = np.zeros((H, W), np.int32)
        for p in m["pads"]:
            cx, cy = (p["rect"][0] + p["rect"][2]) / 2, (p["rect"][1] + p["rect"][3]) / 2
            tx, ty = min(W - 1, max(0, int((cx - x0) / T))), min(H - 1, max(0, int((cy - y0) / T)))
            pc[ty, tx] += 1
        bs = np.zeros((2, H, W), np.float32)
        for l in range(2):
            for y in range(H):
                for x in range(W):
                    bs[l, y, x] = blk[l, y * t:(y + 1) * t, x * t:(x + 1) * t].mean()
        rows, labs = [], []
        bw = (m["bbox"][2] - m["bbox"][0], m["bbox"][3] - m["bbox"][1])
        for kind, cap, cnt in ((0, g["capE"], cE), (1, g["capS"], cS)):
            for l in range(2):
                for y in range(H):
                    for x in range(W):
                        if kind == 0:
                            if x >= W - 1:
                                continue
                            x2, y2 = x + 1, y
                            cx_, cy_ = (x + 1) * T, (y + .5) * T
                            cl = blk[l, y * t:(y + 1) * t, min(blk.shape[2] - 1, (x + 1) * t)]
                        else:
                            if y >= H - 1:
                                continue
                            x2, y2 = x, y + 1
                            cx_, cy_ = (x + .5) * T, (y + 1) * T
                            cl = blk[l, min(blk.shape[1] - 1, (y + 1) * t), x * t:(x + 1) * t]
                        de = min(cx_, cy_, bw[0] - cx_, bw[1] - cy_)
                        rows.append([cap[l, y, x], pc[y, x], pc[y2, x2], bs[l, y, x], bs[l, y2, x2],
                                     1 - cl.mean(), l, de, m["w"], m["clr"], kind])
                        labs.append(cnt[l, y, x])
        X = np.array(rows, np.float32)
        yv = np.array(labs, np.int32)
        np.savez_compressed(f"{OUT}/{name}.npz", X=X, y=yv)
        return dict(name=name, edges=len(yv), used=int((yv > 0).sum()), tracks=int(yv.sum()))
    except Exception as e:  # noqa: BLE001
        return dict(name=name, error=repr(e)[:150])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    for r in (1, 2, 3):
        for p in sorted(glob.glob(f"runs/eval/fr-keepout@v40-e11-r{r}/dev-v2-rs2/*/s0/routed.kicad_pcb")):
            board = p.split("/")[-3]
            jobs.append((p, f"r{r}__{board}"))
    if len(sys.argv) > 1:
        jobs = jobs[:int(sys.argv[1])]
    with Pool(16) as pool:
        res = pool.map(one, jobs, chunksize=1)
    bad = [r for r in res if "error" in r]
    ok = [r for r in res if "error" not in r]
    json.dump(res, open("runs/builder/e075/labels_summary.json", "w"))
    print(json.dumps(dict(boards=len(ok), failed=[(r["name"], r["error"]) for r in bad][:6], n_failed=len(bad),
                          edges=sum(r["edges"] for r in ok), used_edges=sum(r["used"] for r in ok),
                          tracks=sum(r["tracks"] for r in ok))))
