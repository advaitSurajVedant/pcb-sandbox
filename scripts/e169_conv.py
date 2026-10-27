"""E169: pick the DSN pad transform convention by matching pad centers to SES wire endpoints."""
import re, sys
sys.path.insert(0, ".")
from router.fr_keepout import widen_gap as g
for b in ("ExG-A", "P8000-A"):
    w = f"runs/builder/e168/{b}/work/"
    dsn = open(w + "board.dsn").read(); ses = open(w + "raw.ses").read()
    ends = set()
    for m in g.PATH.finditer(ses):
        n = [float(v) for v in m.group(3).split()]
        ends.add((round(n[0]), round(n[1]))); ends.add((round(n[-2]), round(n[-1])))
    for mir in (1, -1):
        for rs in (1, -1):
            pads, _, c = g.parse_dsn_obstacles(dsn, mir, rs)
            hit = sum(1 for x, y, r, l, n in pads if n and any((round(x * 10) + dx, round(y * 10) + dy) in ends for dx in range(-3, 4) for dy in range(-3, 4)))
            print(b, "mirror", mir, "rot", rs, "pads", len(pads), "hits", hit, "clr", c)
