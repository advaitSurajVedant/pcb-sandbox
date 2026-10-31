p = "router/fr_keepout/lane_ribbon.py"
s = open(p).read()
s = s.replace('''            return [(x1 + (x2 - x1) * f, y1 + (y2 - y1) * f)]
        left -= L
    return None
''', '''            return [(x1 + (x2 - x1) * f, y1 + (y2 - y1) * f)]
        left -= L
    return None


def _cut(pts: list, d: float) -> list:
    """the polyline with its first d mm removed."""
    import math
    left = d
    for n, ((x1, y1), (x2, y2)) in enumerate(zip(pts, pts[1:])):
        L = math.hypot(x2 - x1, y2 - y1)
        if L >= left:
            f = left / L if L else 0
            return [(x1 + (x2 - x1) * f, y1 + (y2 - y1) * f)] + [tuple(q) for q in pts[n + 1:]]
        left -= L
    return []
''')
s = s.replace('''        poly = [eps[2]] + ln["pts"][1:-1] + [_trim(ln["pts"][::-1], ln["w"] + ln["clr"] + 0.02)[0]]''',
'''        dd = ln["w"] + ln["clr"] + 0.02
        poly = _cut(_cut(ln["pts"], dd)[::-1], dd)[::-1]''')
open(p, "w").write(s)
