"""E295 per-pass table: for lanes PRESENT in board.dsn and unconnected at stage 08 (drc08.json), the first pass whose
output has an other-net segment on the lane's layer closer than lane w/2 + seg w/2 (a crossing/overlap)."""
import json, math, re
from pathlib import Path
F = Path("runs/builder/e291/full/srambo/all/fr-work")
lanes = json.load(open(F / "lanes.json"))
dsn = (F / "board.dsn").read_text()
present = {int(x) for x in re.findall(r"\(net RIBD_(\d+)\)\(type fix\)", dsn)}
unc = set()
for it in json.load(open("runs/builder/e294/drc08.json"))["unconnected_items"]:
    for i in it["items"]:
        m = re.search(r"\[([^\]]+)\]", i["description"])
        if m:
            unc.add(m.group(1))
passes = [("dsn(fix)", F / "board.kicad_pcb"), ("p2-0(protect)", F / "p2-out-0.kicad_pcb"),
          ("p2-1(protect)", F / "p2-out-1.kicad_pcb"), ("p2-2(protect)", F / "p2-out-2.kicad_pcb")]


def segs(p):
    t = p.read_text()
    names = {n: nm for n, nm in re.findall(r'\(net (\d+) "([^"]*)"\)', t)}
    out = []
    for m in re.finditer(r'\(segment\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)\s+\(width ([\d.]+)\)\s+\(layer "([^"]+)"\)\s+\(net (\d+)\)', t):
        a, b, c, d, w, l, n = m.groups()
        out.append(((float(a), float(b)), (float(c), float(d)), float(w), l, names.get(n, n)))
    return out


def sd(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def segdist(a, b, c, d):
    # crossing -> 0 else min endpoint distances
    def ccw(p, q, r): return (r[1] - p[1]) * (q[0] - p[0]) - (q[1] - p[1]) * (r[0] - p[0])
    if ccw(a, c, d) * ccw(b, c, d) < 0 and ccw(a, b, c) * ccw(a, b, d) < 0:
        return 0.0
    return min(sd(a, c, d), sd(b, c, d), sd(c, a, b), sd(d, a, b))


S = {n: segs(p) for n, p in passes}
rows = []
for k, ln in enumerate(lanes):
    if k not in present or ln["net"] not in unc:
        continue
    first = "none"
    for n, _ in passes:
        hit = 0
        for a, b, w, l, net in S[n]:
            if net == ln["net"] or l != ln["layer"]:
                continue
            if any(segdist(p, q, a, b) < ln["w"] / 2 + w / 2 for p, q in zip(ln["pts"], ln["pts"][1:])):
                hit += 1
        if hit:
            first = "%s(%d)" % (n, hit)
            break
    rows.append((k, ln["net"], ln["layer"], first))
Path("runs/builder/e295/passtable.md").write_text("# E295 first pass with an other-net wire crossing each present-but-unconnected lane\nk net layer first_pass(n wires)\n" + "\n".join(" ".join(map(str, r)) for r in rows) + "\n")
from collections import Counter
print(len(rows), Counter(r[3].split("(")[0] for r in rows))
