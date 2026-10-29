"""E213 step 1: bundle score, track length vs designer, loss table of the guided wires.
usage: uv run python scripts/e213_loss.py <tag> <input.kicad_pcb> <guided.kicad_pcb> <designer raw.kicad_pcb> <plan.json> <out.json>
Loss classes (mm of a laid wire, each sample 0.25 mm along it, first match):
  kept        a neighbour wire (i-1 or i+1 of the bundle) runs beside it on the same layer (the score's own test)
  near_pin    within 2 mm of the wire's own pin (any neighbour state)
  nb_unlaid   neither neighbour has any wire laid
  other_layer a neighbour is beside it but on the other layer
  too_far     otherwise (neighbour laid but not within the gap, or not parallel)"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import autopsy as A  # noqa: E402

tag, inp, ours, des, planf, outf = sys.argv[1:7]
plan = json.load(open(planf))
bi, bo, bd = A.parse_board(Path(inp)), A.parse_board(Path(ours)), A.parse_board(Path(des))
ob, db = A._segs_by_net(bo), A._segs_by_net(bd)
seg_in = A.ratsnest(bi, max_pads=5000)
found = A.find_bundles(bi, inp, seg_in)
rep = A.bundle_report(bo, bd, bi, inp, seg_in, limit=500)


def beside(px, py, ux, uy, dmax, segs, layer=None):
    for o in segs:
        if layer is not None and o[5] != layer:
            continue
        Lo = math.hypot(o[2] - o[0], o[3] - o[1])
        if Lo < 1e-6 or abs(ux * (o[2] - o[0]) / Lo + uy * (o[3] - o[1]) / Lo) < 0.94:
            continue
        if A._pt_seg(px, py, o) <= dmax:
            return True
    return False


def length(by, nets):
    return sum(math.hypot(s[2] - s[0], s[3] - s[1]) for n in nets for s in by.get(n, []))


tot = Counter()
rows = []
allnets = set()
for bi_, bn in enumerate(found):
    nets = bn["nets"]
    allnets |= set(nets)
    pp = min(bn["pitch_a"], bn["pitch_b"])
    pins = {}
    for i, n in enumerate(nets):
        pins[n] = [tuple(bn["ends_a"][i]), tuple(bn["ends_b"][i])] if i < len(bn["ends_a"]) else []
    c = Counter()
    for i, n in enumerate(nets):
        nb = [nets[j] for j in (i - 1, i + 1) if 0 <= j < len(nets)]
        nbsegs = [s for m in nb for s in ob.get(m, [])]
        for s in ob.get(n, []):
            L = math.hypot(s[2] - s[0], s[3] - s[1])
            if L < 1e-6:
                continue
            ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
            dmax = max(0.6, 2.5 * (s[4] + 0.15), 1.2 * pp)
            k = max(1, int(L / 0.25))
            for q in range(k):
                px, py = s[0] + ux * (q + 0.5) * L / k, s[1] + uy * (q + 0.5) * L / k
                w = L / k
                if beside(px, py, ux, uy, dmax, nbsegs, s[5]):
                    c["kept"] += w
                elif any(math.hypot(px - e[0], py - e[1]) <= 2.0 for e in pins[n]):
                    c["near_pin"] += w
                elif not nbsegs:
                    c["nb_unlaid"] += w
                elif beside(px, py, ux, uy, dmax, [t for t in nbsegs if t[5] != s[5]]):
                    c["other_layer"] += w
                else:
                    c["too_far"] += w
    tot.update(c)
    r = rep["list"][bi_]
    rows.append({"a": r["a"], "b": r["b"], "wires": r["wires"], "laid": sum(1 for n in nets if ob.get(n)),
                 "laid_mm": round(sum(c.values()), 1), **{k: round(v, 1) for k, v in c.items()},
                 "designer_mm": r.get("designer_mm"), "ours_vias": r["ours_vias"], "ours_rows": r["ours_vias_grouped"],
                 "des_vias": r.get("designer_vias"), "des_rows": r.get("designer_vias_grouped")})
rows.sort(key=lambda r: -(r["designer_mm"] or 0))
out = {"tag": tag, "score": rep.get("score"), "ours_mm": rep["ours_mm"], "designer_mm": rep.get("designer_mm"),
       "kept_mm": rep.get("kept_mm"), "ours_vias": rep["ours_vias"], "ours_vias_rows": rep["ours_vias_grouped"],
       "designer_vias": rep.get("designer_vias"), "designer_vias_rows": rep.get("designer_vias_grouped"),
       "len_ours_mm": round(length(ob, allnets), 1), "len_designer_mm": round(length(db, allnets), 1),
       "loss_mm": {k: round(v, 1) for k, v in tot.items()}, "bundles": rows}
laid_nets = {n for n in allnets if ob.get(n)}
out["len_laid_nets_ours_mm"], out["len_laid_nets_designer_mm"] = round(length(ob, laid_nets), 1), round(length(db, laid_nets), 1)
out["len_ratio_laid_nets"] = round(out["len_laid_nets_ours_mm"] / max(1e-9, out["len_laid_nets_designer_mm"]), 3)
out["len_ratio"] = round(out["len_ours_mm"] / max(1e-9, out["len_designer_mm"]), 3)
json.dump(out, open(outf, "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "bundles"}))
for r in rows[:8]:
    print(" ".join(f"{k}={v}" for k, v in r.items()))
