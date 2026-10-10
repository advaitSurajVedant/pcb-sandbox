"""pcb-v9x: pad-shape measure on the pad-box pairs of runs/builder/p0-ref-split/rows.jsonl (informational, no routing).

usage: python3 scripts/p0_pad_shapes.py [BOARD]   (BOARD given: only that board's pairs, printed, nothing written)
Writes runs/builder/p0-pad-shapes/{pairs.jsonl,table.tsv,kinds.tsv}; runs pcbnew in-process, pinned to CPUs 8-15,24-31.
Pad shape: pad.GetEffectivePolygon(layer) on each copper layer of the pad; a pad with no copper layer (NPTH) uses
pad.TransformHoleToPolygon (hole shape) on every copper layer. Distance: SHAPE_POLY_SET.SquaredDistance(point) from each polygon's vertices to the other, both ways (nm^2).
"""
import json
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import pcbnew as P  # noqa: E402

from router.place.make_input import KICAD_VERSION  # noqa: E402

assert P.Version().split("+")[0] == KICAD_VERSION
TOL = 1e-3  # eval/placement.py AREA_TOL_MM2
NM2 = 1e12
SRC = R / "runs/builder/p0-ref-split"
OUT = R / "runs/builder/p0-pad-shapes"
CU = [l for l in range(P.PCB_LAYER_ID_COUNT) if P.IsCopperLayer(l)]


def pad_shapes(pad):
    """{copper layer: SHAPE_POLY_SET}"""
    ls = pad.GetLayerSet()
    layers = [l for l in CU if ls.Contains(l)]
    out = {}
    if layers:
        for l in layers:
            out[l] = pad.GetEffectivePolygon(l)
        return out
    s = P.SHAPE_POLY_SET()
    pad.TransformHoleToPolygon(s, 0, 1000, P.ERROR_INSIDE)
    return {l: s for l in CU}


def poly_gap(x, y):
    """min distance (mm) between two disjoint polygon sets: min over each one's vertices to the other (point distance)."""
    best = None
    for u, v in ((x, y), (y, x)):
        for i in range(u.OutlineCount()):
            o = u.COutline(i)
            for j in range(o.PointCount()):
                d = v.SquaredDistance(o.CPoint(j))
                best = d if best is None else min(best, d)
    return math.sqrt(best) / 1e6


def measure(fa, fb):
    pa = [(p, pad_shapes(p)) for p in fa.Pads()]
    pb = [(p, pad_shapes(p)) for p in fb.Pads()]
    n_touch = diff = same = nonet = 0
    gap = None
    for a, sa in pa:
        for b, sb in pb:
            common = [l for l in sa if l in sb]
            if not common:
                continue
            touch = False
            for l in common:
                x, y = sa[l], sb[l]
                if x.OutlineCount() == 0 or y.OutlineCount() == 0:
                    continue
                t = P.SHAPE_POLY_SET(x)
                t.BooleanIntersection(y)
                if t.OutlineCount() and t.Area() / NM2 > TOL:
                    touch = True
                    break
                g = poly_gap(x, y)
                gap = g if gap is None else min(gap, g)
            if touch:
                n_touch += 1
                na, nb = a.GetNetname(), b.GetNetname()
                if not na or not nb:
                    nonet += 1
                elif na != nb:
                    diff += 1
                else:
                    same += 1
    if n_touch:
        gap = 0.0
    return {"pads_a": len(pa), "pads_b": len(pb), "n_touch": n_touch, "touch_diff_net": diff,
            "touch_same_net": same, "touch_no_net": nonet,
            "min_gap_mm": None if gap is None else round(gap, 4)}


def other_reason(row):
    # no_extent parts are not P0 failures in the scorer (no polygon, skipped), so they are not a reason here
    rs = [r for r in row["reasons"] if " overlaps " not in r]
    return bool(rs or row.get("outside") or row.get("keepout_hits")
                or row.get("geometry_error") or row.get("overlap_error") or not row.get("area_ok")
                or not row.get("parsed_ok"))


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    rows = [json.loads(l) for l in open(SRC / "rows.jsonl")]
    pairs_out, table, kinds = [], [], defaultdict(Counter)
    for row in rows:
        if only and row["board"] != only:
            continue
        b = P.LoadBoard(str(SRC / row["board"] / "reference.kicad_pcb"))
        byref = defaultdict(list)
        for f in b.GetFootprints():
            byref[f.GetReference()].append(f)
        cls_n = Counter()
        gaps = []
        for pr in row["pairs"]:
            rec = {"board": row["board"], "a": pr["a"], "b": pr["b"], "mm2": pr["mm2"],
                   "pa": pr["pa"], "pb": pr["pb"]}
            fa, fb = byref.get(pr["a"], []), byref.get(pr["b"], [])
            if len(fa) != 1 or len(fb) != 1:
                rec["class"] = "not measured"
                rec["reason"] = f"{pr['a']} names {len(fa)} footprints, {pr['b']} names {len(fb)}"
            else:
                rec.update(measure(fa[0], fb[0]))
                rec["lib_a"] = str(fa[0].GetFPID().GetLibItemName())
                rec["lib_b"] = str(fb[0].GetFPID().GetLibItemName())
                rec["class"] = ("touch_diff_net" if rec["touch_diff_net"] else
                                "touch_same_or_no_net" if rec["n_touch"] else "apart")
                if rec["class"] == "apart" and rec["min_gap_mm"] is not None:
                    gaps.append(rec["min_gap_mm"])
                for side, f in (("pa", fa[0]), ("pb", fb[0])):
                    if not pr[side]["courtyard"]:
                        kinds[str(f.GetFPID().GetLibItemName())][f.GetPadCount()] += 1
            cls_n[rec["class"]] += 1
            pairs_out.append(rec)
        touch = cls_n["touch_diff_net"] + cls_n["touch_same_or_no_net"]
        table.append([row["board"], len(row["pairs"]), cls_n["touch_diff_net"], cls_n["touch_same_or_no_net"],
                      cls_n["apart"], cls_n["not measured"], min(gaps) if gaps else "",
                      "yes" if (touch == 0 and cls_n["not measured"] == 0 and not other_reason(row)) else "no",
                      "other_reason" if other_reason(row) else ""])
    if only:
        for r in pairs_out:
            print(json.dumps(r))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "pairs.jsonl", "w") as f:
        for r in pairs_out:
            f.write(json.dumps(r) + "\n")
    with open(OUT / "table.tsv", "w") as f:
        f.write("board\tpairs\ttouch_diff_net\ttouch_same_or_no_net\tapart\tnot_measured\tmin_gap_apart_mm\t"
                "pass_if_only_touch\tother_reason\n")
        for t in table:
            f.write("\t".join(map(str, t)) + "\n")
    with open(OUT / "kinds.tsv", "w") as f:
        f.write("lib_item\tpart_instances_in_pairs\tpad_counts\n")
        for k, c in sorted(kinds.items(), key=lambda kv: -sum(kv[1].values())):
            f.write(f"{k}\t{sum(c.values())}\t{dict(c)}\n")
    print(json.dumps({"pairs": len(pairs_out), "classes": Counter(r["class"] for r in pairs_out),
                      "boards": len(table)}))


if __name__ == "__main__":
    main()
