"""E580: how our part positions differ from the designer's around the failed connections. No routing.
For each of the 14 unclean boards: our placed board (v10 place/ input->routed.kicad_pcb footprints) v the designer's
reference.kicad_pcb. Measures (mm): parts bbox area / board bbox area; pads within 2.0 mm of each failed connection's
two ends; gap between the part holding an end and its nearest other part (courtyard bbox gap, else pad-bbox gap).
A failed connection = (net, pad refs) found by snapping its two ends (runs/e580/causes.json has counts only; the list
comes from autopsy(), re-run here) to the nearest pad of that net on our board.
usage: python3 scripts/e580_placediff.py   -> runs/e580/placediff.md, placediff.json"""
import importlib.util
import json
import statistics as S
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "router"))
import pcbnew  # noqa: E402
import e580_launch as L  # noqa: E402

spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = A
spec.loader.exec_module(A)
MM = 1e6
R = 2.0


def load(path):
    b = pcbnew.LoadBoard(str(path))
    parts = {}
    for f in b.GetFootprints():
        ref = f.GetReference()
        pads = {p.GetNumber(): (p.GetPosition().x / MM, p.GetPosition().y / MM, p.GetNetname()) for p in f.Pads()}
        bb = f.GetBoundingBox(False)
        cy = f.GetCourtyard(pcbnew.F_CrtYd)
        if cy is None or cy.OutlineCount() == 0:
            cy = f.GetCourtyard(pcbnew.B_CrtYd)
        if cy is not None and cy.OutlineCount() > 0:
            c = cy.BBox()
            box = (c.GetLeft() / MM, c.GetTop() / MM, c.GetRight() / MM, c.GetBottom() / MM)
        else:
            xs = [v[0] for v in pads.values()] or [0]
            ys = [v[1] for v in pads.values()] or [0]
            box = (min(xs), min(ys), max(xs), max(ys))
        parts[ref] = {"pads": pads, "box": box, "fp_box": (bb.GetLeft() / MM, bb.GetTop() / MM, bb.GetRight() / MM, bb.GetBottom() / MM)}
    eb = b.GetBoardEdgesBoundingBox()
    area = max(eb.GetWidth() * eb.GetHeight() / MM / MM, 1e-6)
    return parts, area


def gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0)
    dy = max(a[1] - b[3], b[1] - a[3], 0)
    return (dx * dx + dy * dy) ** 0.5


def part_gap(parts, ref):
    return min([gap(parts[ref]["box"], v["box"]) for r, v in parts.items() if r != ref] or [float("nan")])


def bbox_ratio(parts, area):
    bs = [v["box"] for v in parts.values()]
    return (max(b[2] for b in bs) - min(b[0] for b in bs)) * (max(b[3] for b in bs) - min(b[1] for b in bs)) / area


def snap(parts, net, xy):
    best = None
    for ref, v in parts.items():
        for num, (x, y, n) in v["pads"].items():
            if n != net:
                continue
            d = ((x - xy[0]) ** 2 + (y - xy[1]) ** 2) ** 0.5
            if best is None or d < best[0]:
                best = (d, ref, num)
    return best


def near(parts, xy):
    return sum(1 for v in parts.values() for (x, y, _n) in v["pads"].values() if ((x - xy[0]) ** 2 + (y - xy[1]) ** 2) ** 0.5 <= R)


def med(x):
    x = [v for v in x if v == v]
    return round(S.median(x), 2) if x else None


def main():
    rows, bycause = [], {}
    for r in L.boards():
        b = r["board"]
        d = L.V10 / b
        ours, oa = load(d / "routed.kicad_pcb")
        des, da = load(L.DESIGNER / b / "reference.kicad_pcb")
        a = A.autopsy(d / "routed.kicad_pcb", d / "place" / "input.kicad_pcb", A._designer(ROOT, b), kicad=True)
        m = {k: [] for k in ("o_near", "d_near", "o_gap", "d_gap", "o_dist", "d_dist")}
        n = skipped = 0
        for c in a["list"]:
            ends = [snap(ours, c["net"], c[k]) for k in ("a", "b")]
            if not all(ends) or not all(e[1] in des and e[2] in des[e[1]]["pads"] for e in ends):
                skipped += 1
                continue
            n += 1
            vals = {"o_near": [], "d_near": [], "o_gap": [], "d_gap": []}
            dp = []
            for _d0, ref, num in ends:
                vals["o_near"].append(near(ours, ours[ref]["pads"][num][:2]))
                vals["d_near"].append(near(des, des[ref]["pads"][num][:2]))
                vals["o_gap"].append(part_gap(ours, ref))
                vals["d_gap"].append(part_gap(des, ref))
                dp.append((ref, num))
            od = [ours[r_]["pads"][n_][:2] for r_, n_ in dp]
            dd = [des[r_]["pads"][n_][:2] for r_, n_ in dp]
            m["o_dist"].append(((od[0][0] - od[1][0]) ** 2 + (od[0][1] - od[1][1]) ** 2) ** 0.5)
            m["d_dist"].append(((dd[0][0] - dd[1][0]) ** 2 + (dd[0][1] - dd[1][1]) ** 2) ** 0.5)
            for k in vals:
                m[k].append(S.mean(vals[k]))  # mean of the two ends
            bycause.setdefault(c["class"], {k: [] for k in m})
            for k in m:
                bycause[c["class"]][k].append(m[k][-1])
        rows.append({"board": b, "n": n, "skipped": skipped, "bbox_o": round(bbox_ratio(ours, oa), 3), "bbox_d": round(bbox_ratio(des, da), 3),
                     **{k: med(v) for k, v in m.items()}})
        print(b, n, skipped, file=sys.stderr)
    cause = {c: {"n": len(v["o_near"]), **{k: med(x) for k, x in v.items()}} for c, v in bycause.items()}
    (ROOT / "runs/e580/placediff.json").write_text(json.dumps({"boards": rows, "causes": cause}, indent=1))
    L1 = ["# E580 placement difference (medians over each board's failed connections; ours v designer; mm)",
          "near = pads within 2.0 mm of a connection end (mean of its 2 ends); gap = part to nearest other part (courtyard); dist = pad-to-pad of the connection; bbox = parts bbox / board bbox",
          "", "| board | n (skipped) | bbox o/d | near o/d | gap o/d | dist o/d |", "|---|---|---|---|---|---|"]
    for x in rows:
        L1.append(f"| {x['board']} | {x['n']} ({x['skipped']}) | {x['bbox_o']}/{x['bbox_d']} | {x['o_near']}/{x['d_near']} | {x['o_gap']}/{x['d_gap']} | {x['o_dist']}/{x['d_dist']} |")
    L1 += ["", "| cause | n | near o/d | gap o/d | dist o/d |", "|---|---|---|---|---|"]
    for c, x in sorted(cause.items()):
        L1.append(f"| {c} | {x['n']} | {x['o_near']}/{x['d_near']} | {x['o_gap']}/{x['d_gap']} | {x['o_dist']}/{x['d_dist']} |")
    (ROOT / "runs/e580/placediff.md").write_text("\n".join(L1) + "\n")
    print(json.dumps({"boards": len(rows), "causes": cause})[:600])


main()
