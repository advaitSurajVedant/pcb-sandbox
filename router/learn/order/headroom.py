"""E064 step 1: does the bus order change how many connections the core's corridor search places?
usage: /usr/bin/python3 -m router.learn.order.headroom <max_boards> [out.json]
Per board (not in dev-v2, 2+ buses): default order + 32 seeded random permutations, no deadline (search is fast).
Metric: connections in placed corridors (sum of lanes) and corridors placed. Needs pcbnew."""
import json
import random
import sys
import time
from pathlib import Path

from router.bundle_core import core, model, ribbons, corridor
from router.fr_keepout import plan_input, keepout

ROOT = Path(__file__).resolve().parents[3]


def setup(path):
    d = plan_input.load(path, None)
    d["conns"], _ = core.same_net_conns(d["conns"], core.pad_nets(path))
    odd = core.odd_via_nets(path)
    d["conns"] = [c for c in d["conns"] if c["net"] not in odd]
    d["deadline"] = None
    core.canon_layers(d, path)
    d["mask_mm"] = keepout.pad_to_mask_mm(path)
    d["edge_mm"] = keepout.board_minima(Path(path).with_suffix(".kicad_pro")).get("min_copper_edge_clearance", 0.0)
    mn = keepout.board_minima(Path(path).with_suffix(".kicad_pro"))
    d["via"] = model.via_dims(Path(path).with_suffix(".kicad_pro"), mn)
    pitch = model.rule_pitch(d)
    return d, model.build_grid(d), ribbons.find_ribbons(d, pitch), pitch


def run(rb, grid, d, pitch, order):
    r = corridor.search(rb, grid, d["conns"], pitch, None, None, order)
    return sum(p["lanes"] for p in r["placed"]), len(r["placed"])


def main():
    nmax = int(sys.argv[1])
    out = sys.argv[2] if len(sys.argv) > 2 else str(ROOT / "runs/builder/e064/headroom.json")
    dev = set(json.load(open(ROOT / "data/manifests/dev-v2.json"))["ids"])
    ids = [json.loads(ln) for ln in open(ROOT / "data/manifest.jsonl")]
    ids = [r for r in ids if r["id"] not in dev and (ROOT / "data/boards" / r["id"] / "input.kicad_pcb").exists()]
    ids.sort(key=lambda r: int(r.get("pads") or 0))
    rows, t0 = [], time.monotonic()
    for r in ids:
        if len(rows) >= nmax:
            break
        p = ROOT / "data/boards" / r["id"] / "input.kicad_pcb"
        try:
            d, grid, rb, pitch = setup(p)
            if len(rb) < 2:
                continue
            t1 = time.monotonic()
            base = run(rb, grid, d, pitch, None)
            res = []
            for s in range(32):
                o = list(range(len(rb)))
                random.Random(s).shuffle(o)
                res.append(run(rb, grid, d, pitch, o))
        except Exception as e:
            print("skip", r["id"], str(e)[:80], flush=True)
            continue
        rows.append({"board": r["id"], "groups": len(rb), "default": base, "random": res,
                     "s": round(time.monotonic() - t1, 1)})
        print(r["id"], len(rb), base, max(x[0] for x in res), rows[-1]["s"], flush=True)
        json.dump(rows, open(out, "w"))
    n = len(rows)
    better = sum(1 for x in rows if max(y[0] for y in x["random"]) > x["default"][0])
    gain = sum(max(y[0] for y in x["random"]) - x["default"][0] for x in rows) / max(n, 1)
    med = sum(sorted(y[0] for y in x["random"])[16] - x["default"][0] for x in rows) / max(n, 1)
    print(json.dumps({"n": n, "share_best32_gt_default": round(better / max(n, 1), 3),
                      "mean_gain_best": round(gain, 2), "mean_median_minus_default": round(med, 2),
                      "total_s": int(time.monotonic() - t0)}))


main()
