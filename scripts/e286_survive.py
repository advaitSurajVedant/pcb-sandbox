"""E286: hard-net track length (mm) in each stage snapshot. usage: e286_survive.py <board>"""
import json
import math
import re
import sys
from pathlib import Path

b = sys.argv[1]
base = Path("runs/builder/e286")
nets = set(json.loads((base / (b + "_hard.json")).read_text())["nets"])
sd = base / "H" / b / "stages"
out = []
seg = re.compile(r'\(segment\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)[^\n]*\n?[\s\S]*?\(net (\d+)\)')
for f in sorted(sd.glob("*.kicad_pcb")):
    t = f.read_text()
    ids = {m.group(1) for m in re.finditer(r'\(net (\d+) "([^"]*)"\)', t) if m.group(2) in nets}
    tot = 0.0
    for m in seg.finditer(t):
        if m.group(5) in ids:
            tot += math.hypot(float(m.group(3)) - float(m.group(1)), float(m.group(4)) - float(m.group(2)))
    out.append(f.name[:2] + "=" + str(round(tot)))
print(b, len(nets), len(ids), " ".join(out))
