"""pcb-2cs8: unit check of gridroute_x._arc_chords (run with /usr/bin/python3). Also patches the sweep logic."""
import math
import re
from pathlib import Path

import pcbnew

MM = 1_000_000
P = Path("scripts/gridroute_x.py")
src = P.read_text()
if "d1 = (am - a0) % two" in src:
    i = src.index("    d1 = (am - a0) % two\n")
    j = src.index("    step = 2 * math.acos")
    src = src[:i] + "    ccw = (a1 - a0) % two\n    sweep = ccw if (am - a0) % two < ccw else ccw - two\n" + src[j:]
    P.write_text(src)
i, j = src.index("def _arc_chords"), src.index("def main")


class _V:
    def __new__(c, x, y):
        return pcbnew.VECTOR2I(int(x), int(y))


ns = dict(math=math, MM=MM, _V=_V)
exec(src[i:j], ns)


class D:
    def __init__(s, a, m, b):
        s.a, s.m, s.b = a, m, b

    def GetStart(s):
        return _V(*s.a)

    def GetArcMid(s):
        return _V(*s.m)

    def GetEnd(s):
        return _V(*s.b)


R = 5 * MM


def f(t):
    return (R * math.cos(math.radians(t)), R * math.sin(math.radians(t)))


for a0, am, a1 in [(0, 45, 90), (90, 45, 0), (10, 200, 350), (350, 200, 10)]:
    ch = ns["_arc_chords"](D(f(a0), f(am), f(a1)))
    sag = R - min(math.hypot((c[0].x + c[1].x) / 2, (c[0].y + c[1].y) / 2) for c in ch)
    print(a0, am, a1, len(ch), (ch[0][0].x, ch[0][0].y), (ch[-1][1].x, ch[-1][1].y), round(sag / MM, 4))
