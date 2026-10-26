"""E144 step 2: precision/recall of the bundle finders against the designers' copper, on the learning corpus.
Label ("ran side by side"): a net of a part pair's group (net-level, 2+ signals) the designer routed on one layer with no via
whose copper lies within 1.0 mm of a sibling net's copper on that same layer for >= half of its length.
Predicted: nets in a bundle's one-layer set (old = MST order test, level="mst" through=False no split; new = net-level, min 3).
usage: e144_label.py [workers]   -> runs/builder/e144/label.json (one row per board)"""
import json, math, sys, time, collections
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e144_bundles as B
A = B.A
ROOT = Path.home() / "pcb-data/pcbench"


def pts_of(d):
    out = collections.defaultdict(lambda: collections.defaultdict(list))   # net name -> layer -> points
    for t in d["tracks"]:
        n = d["nets"][t[6]]
        L = math.hypot(t[2] - t[0], t[3] - t[1])
        k = max(1, int(L / 0.4))
        for i in range(k + 1):
            out[n][t[5]].append((t[0] + (t[2] - t[0]) * i / k, t[1] + (t[3] - t[1]) * i / k))
    return out


def one_board(name):
    raw = Path("runs/fixtures") / name / "raw.kicad_pcb"
    inp = ROOT / name / "unrouted.kicad_pcb"
    try:
        rows, seg, bi = B.find_bundles(inp, min_n=2, split_rows=True)
        rows3, _, _ = B.find_bundles(inp, min_n=3, split_rows=True)
        rowsold, segold, biold = B.find_bundles(inp, min_n=3, through=False, split_rows=False, level="mst")
        d = A.parse_board(raw)
    except Exception as e:   # noqa
        return {"board": name, "error": str(e)[:80]}
    one = A._one_layer_nets(d) or set()
    P = pts_of(d)
    grid = {}

    def cells(n, l):
        key = (n, l)
        if key not in grid:
            g = collections.defaultdict(list)
            for p in P[n][l]:
                g[(int(p[0]), int(p[1]))].append(p)
            grid[key] = g
        return grid[key]

    def near(g, p):
        cx, cy = int(p[0]), int(p[1])
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for q in g.get((cx + i, cy + j), ()):
                    if (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 <= 1.0:
                        return True
        return False

    nets = bi["nets"]
    pred_new = {nets[i] for r in rows3 for i in r["items"]}
    in3 = {nets[i] for r in rows3 for i in r["all_items"]}
    pred_old = {biold["nets"][segold[i][4]] for r in rowsold for i in r["items"]}
    uni = {}
    for r in rows:
        names = [nets[i] for i in r["all_items"]]
        for n in names:
            if n in uni:
                continue
            uni[n] = (False, len(names), r["a"], r["b"])
            if n not in one or len(P[n]) != 1:
                continue
            l = next(iter(P[n]))
            pn = P[n][l]
            for m in names:
                if m == n or m not in one or set(P[m]) != {l}:
                    continue
                g = cells(m, l)
                if pn and sum(near(g, p) for p in pn) >= 0.5 * len(pn):
                    uni[n] = (True, len(names), r["a"], r["b"])
                    break
    pos = {n for n, v in uni.items() if v[0]}
    # positives the old test also misses on the net universe are judged on the same nets
    return {"board": name, "conns": len(seg), "universe": len(uni), "pos": len(pos),
            "new_pred": len(pred_new & set(uni)), "new_tp": len(pred_new & pos),
            "old_pred": len(pred_old & set(uni)), "old_tp": len(pred_old & pos),
            "pos_missed_size2": len([n for n in pos if n not in in3]),
            "pos_missed_crosser": len([n for n in pos if n in in3 and n not in pred_new]),
            "old_pred_all": len(pred_old), "old_tp_all": len(pred_old & pos)}


if __name__ == "__main__":
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    split = json.load(open("runs/builder/e076/splits.json"))
    ok = set(split["train"]) | set(split["val"]) | set(split["test"])
    names = [fx.name for fx in sorted(Path("runs/fixtures").iterdir())
             if (fx / "raw.kicad_pcb").exists() and (ROOT / fx.name / "unrouted.kicad_pcb").exists() and fx.name in ok]
    t0 = time.time()
    with Pool(w) as p:
        res = p.map(one_board, names, chunksize=4)
    Path("runs/builder/e144/label.json").write_text(json.dumps(res))
    print(json.dumps({"boards": len(res), "s": round(time.time() - t0)}))
