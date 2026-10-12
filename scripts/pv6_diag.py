"""placement-v6 diagnostic: which parts moved between v4's and v6's placed board, and the netless items near them.
usage: python scripts/pv6_diag.py BOARD  (place-v2 board name)"""
import re
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
b = sys.argv[1]
a = R / f"runs/eval/placement-v4-place-v2-e7-r2/place-v2/{b}/placed.kicad_pcb"
c = R / f"runs/builder/placement-v6/v2/{b}/placed.kicad_pcb"


def poss(path):
    out = {}
    for blk in re.split(r"\n\t\(footprint ", Path(path).read_text())[1:]:
        m = re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)", blk)
        u = re.search(r'\n\t\t\(uuid "([^"]+)"\)', blk)
        r = re.search(r'\(property "Reference" "([^"]+)"', blk)
        if m and u:
            out[u.group(1)] = (r.group(1) if r else "?", float(m.group(1)), float(m.group(2)), float(m.group(3) or 0))
    return out


pa, pc = poss(a), poss(c)
n = 0
for u, v in pa.items():
    w = pc[u]
    if max(abs(v[1] - w[1]), abs(v[2] - w[2]), abs(v[3] - w[3])) > 1e-4:
        n += 1
        if n <= 12:
            print(v[0], "v4", v[1:], "v6", w[1:])
print("moved", n, "of", len(pa))
