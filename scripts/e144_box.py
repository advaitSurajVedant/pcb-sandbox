"""E144 probe: for a part pair, the designer's vias and track layers inside the box between the parts; our routed board's too.
usage: e144_box.py <board> <refA> <refB> [ours.kicad_pcb]"""
import sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e144_bundles as B
A = B.A
name, ra, rb = sys.argv[1:4]
inp = Path.home() / "pcb-data/pcbench" / name / "unrouted.kicad_pcb"
raw = Path("runs/fixtures") / name / "raw.kicad_pcb"
own = A._pad_owners(str(inp))
pts = collections.defaultdict(list)
for lst in own.values():
    for it in lst:
        pts[it[2]].append((it[0], it[1]))
ax = [p for p in pts[ra]]; bx = [p for p in pts[rb]]
allp = ax + bx
x0, x1 = min(p[0] for p in allp), max(p[0] for p in allp)
y0, y1 = min(p[1] for p in allp), max(p[1] for p in allp)
print("box", round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1), "A bbox", [round(v, 1) for v in (min(p[0] for p in ax), min(p[1] for p in ax), max(p[0] for p in ax), max(p[1] for p in ax))],
      "B bbox", [round(v, 1) for v in (min(p[0] for p in bx), min(p[1] for p in bx), max(p[0] for p in bx), max(p[1] for p in bx))])
for label, path in [("designer", raw)] + ([("ours", Path(sys.argv[4]))] if len(sys.argv) > 4 else []):
    d = A.parse_board(path)
    vias = [v for v in d["vias"] if x0 <= v[0] <= x1 and y0 <= v[1] <= y1]
    lay = collections.Counter()
    mm = 0.0
    for t in d["tracks"]:
        if x0 <= (t[0] + t[2]) / 2 <= x1 and y0 <= (t[1] + t[3]) / 2 <= y1:
            lay[d["layers"][t[5]]] += ((t[2] - t[0]) ** 2 + (t[3] - t[1]) ** 2) ** 0.5
    print(label, "vias in box", len(vias), "signal vias", sum(1 for v in vias if d["nets"][v[4]] and "GND" not in d["nets"][v[4]]), "track mm by layer", {k: round(v) for k, v in lay.items()})
