"""E279: which stand-in halves did Freerouting leave open? usage: e279_open.py <fr-work dir> -> JSON (by lane rank in group)"""
import re, sys, json, math
from pathlib import Path
d = Path(sys.argv[1])
dsn = (d / "board.dsn").read_text()
ses = (d / "board.ses").read_text()
L = json.load(open(d / "lanes.json"))
pl = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in re.finditer(r"\(place (RS\d+[AB]) ([-\d.]+) ([-\d.]+)", dsn)}
ends = []
for m in re.finditer(r"\(path \S+ \d+\s+([-\d.\s]+)\)", ses):
    v = [float(x) for x in m.group(1).split()]
    pts = list(zip(v[0::2], v[1::2]))
    if pts:
        ends += [pts[0], pts[-1]]
for m in re.finditer(r"\(via \S+ ([-\d.]+) ([-\d.]+)", ses):
    ends.append((float(m.group(1)), float(m.group(2))))
def hit(p):
    return any(math.hypot(p[0] * 10 - e[0], p[1] * 10 - e[1]) < 3 for e in ends)
rank, rows, grp = {}, [], {}
for k, ln in enumerate(L):
    g = ln.get("group")
    r = grp.get(g, 0); grp[g] = r + 1
    a, b = "RS%dA" % k, "RS%dB" % k
    if a in pl:
        rows.append((r, hit(pl[a]), hit(pl[b])))
tot = len(rows) * 2
op = sum((not x) + (not y) for _, x, y in rows)
byr = {}
for r, x, y in rows:
    byr.setdefault(r, [0, 0]); byr[r][0] += (not x) + (not y); byr[r][1] += 2
print(json.dumps(dict(halves=tot, open=op, open_start=sum(not x for _, x, _ in rows), open_end=sum(not y for _, _, y in rows),
                      by_rank={r: "%d/%d" % tuple(v) for r, v in sorted(byr.items())})))
