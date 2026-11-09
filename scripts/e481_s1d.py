"""E481 s1d: the 13 true extra KK tracks in 01-import: in ses? cross which fix wires? <=20 lines."""
import re, json, math, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
src = open(R/"scripts/e481_s1.py").read().split("nonbus = ")[0]
exec(compile(src, "e481", "exec"))
pl_pts = {tuple(round(x, 2) for x in p) for s in PS for p in (s["a"], s["b"])}
ext = [t for t in bus if keyw(*t) not in dk and not all(tuple(round(x, 2) for x in p) in pl_pts for p in t[:2])]
print("true extras:", len(ext), "in ses:", sum(onseg(t, ses) for t in ext))
for t in ext[:13]:
    x = [w[3][-3:] for w in dwires if w[2] == t[2] and inter(t[0], t[1], w[0], w[1])]
    print(t[2], t[3][-3:], [round(v, 2) for p in t[:2] for v in p], "crosses fix:", x, "ses:", onseg(t, ses))
# do any ses KK-net tracks exist at all, and how many mm
print("ses KK tracks:", sum(1 for s in ses if s[3].endswith(BUS)))
