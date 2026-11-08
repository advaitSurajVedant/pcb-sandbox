"""E422: KiCad DRC of a board (default: poncho designer raw), print violations within 2.5 mm of each given point.
usage: python3 scripts/e422_drc.py <board> <out.json> x,y [x,y ...]"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
board, out = sys.argv[1], sys.argv[2]
pts = [tuple(map(float, a.split(","))) for a in sys.argv[3:]]
subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-all", "--units", "mm", "-o", out, board],
               capture_output=True, text=True)
d = json.load(open(out))
near = [v for v in d["violations"] if any(abs(i["pos"]["x"] - x) < 2.5 and abs(i["pos"]["y"] - y) < 2.5 for i in v["items"] for x, y in pts)]
print(len(d["violations"]), "total;", len(near), "near the points")
for v in near[:8]:
    print(v["type"], v["description"][:100])
