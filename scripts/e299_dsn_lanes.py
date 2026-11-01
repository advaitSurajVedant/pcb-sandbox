"""E299: lanes of lanes.json present as (type fix) wires in the board.dsn. usage: e299_dsn_lanes.py <board>"""
import json, math, re, sys
from pathlib import Path
d = Path("runs/builder/e299") / sys.argv[1] / "fr-work"
lanes = json.loads((d / "lanes.json").read_text())
txt = (d / "board.dsn").read_text()
w = re.findall(r"\(wire \(path (\S+) (\d+)\s+([^)]*)\)\(net ([^)]*)\)\(type fix\)", txt)
nets = [x[3].strip('"') for x in w]
ln = lambda p: sum(math.dist(p[i], p[i + 1]) for i in range(len(p) - 1))
tot = sum(ln(l["pts"]) for l in lanes)
dsn_mm = 0
for x in w:
    n = [float(v) for v in x[2].split()]
    pts = [(n[i] / 1000, -n[i + 1] / 1000) for i in range(0, len(n) - 1, 2)]
    dsn_mm += ln(pts)
print(f"lanes {len(lanes)} ({tot:.0f} mm); fixed wires in dsn {len(w)} ({dsn_mm:.0f} mm)")
print("dsn fixed nets:", sorted(set(nets)))
print("lane nets:", [l["net"] for l in lanes])
