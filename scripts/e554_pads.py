"""E554 s1: for each violating pair, nearest input pad (ref, distance) at each violation point, and gap spread.
usage: e554_pads.py <s0 dir> <tag>"""
import collections
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import geom, sexpr  # noqa: E402

D = pathlib.Path(sys.argv[1])
tag = sys.argv[2]
inp = sexpr.parse_file(D / "input.kicad_pcb")
pads = geom.pads(inp)
rows = json.load(open(ROOT / f"runs/builder/e554/pairs_{tag}.json"))
cnt = collections.Counter()
gaps = collections.Counter()
for r in rows:
    refs = []
    for p in r["pos"]:
        best = min(pads, key=lambda q: math.hypot(q.x - p["x"], q.y - p["y"]))
        d = math.hypot(best.x - p["x"], best.y - p["y"])
        refs.append((best.ref, round(d, 2)))
    cnt[tuple(sorted({a for a, _ in refs}))] += 1
    gaps[(r["type"], round(r["act"] or 0, 3), tuple(sorted(r["w"])))] += 1
for k, v in cnt.most_common(8):
    print(v, k)
for k, v in sorted(gaps.items()):
    print(v, k)
