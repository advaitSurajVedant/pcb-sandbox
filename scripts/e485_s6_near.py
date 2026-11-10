"""E485 s6 offline: of B's extra opens, how many lie near the locked bus corridor (KK0-2 wires). No job.
Needs runs/builder/e485/s6_full_{A,B}.json (autopsy board --json). Writes s6_near.json, prints a summary."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/e485"
T = (OUT / "B/routed.kicad_pcb").read_text()
ids = {m.group(1) for m in re.finditer(r'\(net (\d+) "/Clocks & CRTC/KK[012]"\)', T)}
segs = []
for m in re.finditer(r"\(segment\s+\(start ([\-\d.]+) ([\-\d.]+)\)\s+\(end ([\-\d.]+) ([\-\d.]+)\).*?\(net (\d+)\)", T, re.S):
    if m.group(5) in ids:
        segs.append(tuple(map(float, m.groups()[:4])))


def dseg(p, s):
    x, y = p
    x1, y1, x2, y2 = s
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / L))
    return ((x - x1 - t * dx) ** 2 + (y - y1 - t * dy) ** 2) ** 0.5


def dbus(p):
    return min(dseg(p, s) for s in segs)


def crosses(a, b):
    n = 40
    return min(dbus((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1))


R = 3.0
res = {"segs": len(segs)}
for arm in "AB":
    o = json.load(open(OUT / ("s6_full_%s.json" % arm)))
    near = {"end": 0, "line": 0, "any": 0}
    by = {}
    for c in o["list"]:
        a, b = c["a"], c["b"]
        e = min(dbus(a), dbus(b)) <= R
        l = crosses(a, b) <= R
        k = (c["class"],)
        d = by.setdefault(c["class"], [0, 0])
        d[0] += 1
        d[1] += (e or l)
        near["end"] += e
        near["line"] += l
        near["any"] += (e or l)
    res[arm] = dict(opens=len(o["list"]), near=near, by_class=by)
print(json.dumps(res))
(OUT / "s6_near.json").write_text(json.dumps(res, indent=1))
