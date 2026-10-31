"""E274: how many ribbon segments are still in copper after each stage. usage: python3 scripts/e274_survive.py <board dir under runs/builder/e274>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e266_split as S
ap, ROOT = S.ap, S.ROOT
d = ROOT / "runs/builder/e274" / sys.argv[1] / "on"
rib = ap.parse_board(d / "stages/01-ribbons.kicad_pcb")["tracks"]
rib = [t for t in rib if (t[2] - t[0]) ** 2 + (t[3] - t[1]) ** 2 > 4]
print("ribbon segs", len(rib))
for f in sorted((d / "stages").glob("*.kicad_pcb")) + [d / "routed.kicad_pcb"]:
    b = ap.parse_board(f)
    n = 0
    for r in rib:
        for q in b["tracks"]:
            if q[5] == r[5] and ap._pt_seg(r[0], r[1], (q[0], q[1], q[2], q[3])) < 0.03 and ap._pt_seg(r[2], r[3], (q[0], q[1], q[2], q[3])) < 0.03:
                n += 1
                break
    print(f.name, n)
