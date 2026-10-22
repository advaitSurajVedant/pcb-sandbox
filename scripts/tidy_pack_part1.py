"""pcb-n6c8 part 1: upper bound of a pack pass on v37's 3 e10 runs (small+medium clean boards). Informational."""
import json
import math
import os
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import structure, tidy  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.strtree import STRtree  # noqa: E402

SUITE = "dev-v2-rs2"
NUM = [json.loads(ln) for ln in (ROOT / "runs/referee/pcb-932l/numbers.jsonl").read_text().splitlines()]
RECS = {b: e["record"] for b, e in
        json.loads((ROOT / ("eval/structure_records/" + SUITE + ".json")).read_text())["boards"].items()}


def pack(board, c):
    wires = [list(w) for w in board["wires"] if w[6]]
    vias = [(v[0], v[1]) for v in board["vias"]]
    polys = [Polygon(p) for p, cu in board["pads"]]
    tree = STRtree(polys) if polys else None
    ends = defaultdict(list)
    for i, w in enumerate(wires):
        for k, (x, y) in enumerate(((w[0], w[1]), (w[2], w[3]))):
            ends[(w[5], w[6], round(x, 3), round(y, 3))].append((i, k))

    def free(w, k):
        x, y = (w[0], w[1]) if k == 0 else (w[2], w[3])
        grp = ends[(w[5], w[6], round(x, 3), round(y, 3))]
        if len(grp) != 2:
            return None
        if any(math.hypot(x - vx, y - vy) < 0.3 for vx, vy in vias):
            return None
        if tree is not None and len(tree.query(Point(x, y).buffer(0.01), predicate="intersects")):
            return None
        return grp

    by_layer = defaultdict(list)
    for i, w in enumerate(wires):
        if tidy.seg_len(w) > 1e-6:
            by_layer[w[5]].append(i)
    moved = 0
    new = [list(w) for w in wires]
    done = set()
    for i, a in enumerate(wires):
        la = tidy.seg_len(a)
        if la < 1.0 or i in done:
            continue
        ga, gb = free(a, 0), free(a, 1)
        if not ga or not gb:
            continue
        pa = [g for g in ga if g[0] != i]
        pb = [g for g in gb if g[0] != i]
        if len(pa) != 1 or len(pb) != 1 or pa[0][0] in done or pb[0][0] in done or pa[0][0] == pb[0][0]:
            continue
        ux, uy = (a[2] - a[0]) / la, (a[3] - a[1]) / la
        da = tidy.direction(a)
        best = None
        for j in by_layer[a[5]]:
            b = wires[j]
            if b[6] == a[6] or tidy.turn(da, tidy.direction(b)) > 5:
                continue
            t1 = (b[0] - a[0]) * ux + (b[1] - a[1]) * uy
            t2 = (b[2] - a[0]) * ux + (b[3] - a[1]) * uy
            lo, hi = max(0, min(t1, t2)), min(la, max(t1, t2))
            if hi - lo < 1.0:
                continue
            n1 = -(b[0] - a[0]) * uy + (b[1] - a[1]) * ux
            n2 = -(b[2] - a[0]) * uy + (b[3] - a[1]) * ux
            mid = (lo + hi) / 2
            n = n1 if abs(t2 - t1) < 1e-9 else n1 + (n2 - n1) * (mid - t1) / (t2 - t1)
            u = (a[4] + b[4]) / 2 + c
            if 3 * u < abs(n) <= 6 * u:
                tgt = abs(n) - u
                if best is None or tgt < best[0]:
                    best = (tgt, math.copysign(1, n))
        if best is None:
            continue
        s, sg = best
        ok = True
        upd = []
        for g, endk in ((pa[0], 0), (pb[0], 1)):
            adj = wires[g[0]]
            px, py = (a[0], a[1]) if endk == 0 else (a[2], a[3])
            qx, qy = (adj[2], adj[3]) if g[1] == 0 else (adj[0], adj[1])
            dx, dy = px - qx, py - qy
            ld = math.hypot(dx, dy)
            if ld < 1e-6:
                ok = False
                break
            dx, dy = dx / ld, dy / ld
            den = -dx * uy + dy * ux
            if abs(den) < 0.2:
                ok = False
                break
            t = (s * sg - (-(qx - a[0]) * uy + (qy - a[1]) * ux)) / den
            if t < 0.0:
                ok = False
                break
            upd.append((g, qx + t * dx, qy + t * dy))
        if not ok:
            continue
        for g, nx, ny in upd:
            w = new[g[0]]
            if g[1] == 0:
                w[0], w[1] = nx, ny
            else:
                w[2], w[3] = nx, ny
        na = new[i]
        na[0], na[1] = upd[0][1], upd[0][2]
        na[2], na[3] = upd[1][1], upd[1][2]
        done.update({i, pa[0][0], pb[0][0]})
        moved += 1
    return moved, new


def work(t):
    bid, side, path, c = t
    b = structure.read_board(path)
    base = tidy.numbers(b, c)
    moved, new = pack(b, c)
    b2 = dict(b)
    b2["wires"] = [tuple(w) for w in new]
    return bid, side, base, tidy.numbers(b2, c), moved


def main():
    os.sched_setaffinity(0, {0, 1, 2, 3})
    tasks = []
    for r in NUM:
        if r["side"] in ("r1", "r2", "r3") and r["clean"] and r["band"] in ("small", "medium"):
            p = ROOT / ("runs/eval/fr-keepout@v37-e10-" + r["side"] + "/" + SUITE + "/" + r["board"]
                        + "/s0/routed.kicad_pcb")
            tasks.append((r["board"], r["side"], str(p), float(RECS[r["board"]]["c_mm"])))
    with Pool(4) as pool:
        res = pool.map(work, tasks, chunksize=1)
    band = {r["board"]: r["band"] for r in NUM}
    des = {r["board"]: r for r in NUM if r["side"] == "designer"}
    sides = ("r1", "r2", "r3")
    bar = {s: {} for s in sides}
    cand = {s: {} for s in sides}
    mv = defaultdict(int)
    for bid, s, base, new, moved in res:
        bar[s][bid] = {"clean": True, "nums": base}
        cand[s][bid] = {"clean": True, "nums": new}
        mv[bid] += moved
    keep = set.intersection(*(set(bar[s]) for s in sides))
    bar = {s: {b: v for b, v in bar[s].items() if b in keep} for s in sides}
    cand = {s: {b: v for b, v in cand[s].items() if b in keep} for s in sides}
    out = tidy.decide([bar[s] for s in sides], [cand[s] for s in sides], des, band, [0, 0, 0], [0, 0, 0])
    lines = ["# pcb-n6c8 part 1: pack upper bound (builder numbers, informational)", ""]
    ok = False
    for bd, v in out["bands"].items():
        lines.append("## %s (n=%d) closer=%s worse=%s" % (bd, v["n_domain"], v["closer"], v["worse"]))
        for k, p in v["numbers"].items():
            lines.append("- %s: M=%s floor=%s %s (closer %d, worse %d, n %d)" % (
                k, p["median_change"], p["floor"], p["state"], p["boards_closer"], p["boards_worse"], p["n"]))
        if bd in ("small", "medium") and {"m5_side_by_side", "m6_bundles"} <= set(v["closer"]):
            ok = True
    lines += ["", "boards with a moved segment (any run): %d of %d; total moves %d" % (
        sum(1 for v in mv.values() if v), len(mv), sum(mv.values())), "PRE-RULED go to part 2: %s" % ok]
    (ROOT / "runs/builder/tidy-small-pack/part1.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:24]))


if __name__ == "__main__":
    main()
