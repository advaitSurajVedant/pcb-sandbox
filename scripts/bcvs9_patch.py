f = "router/bundle_core/stubs.py"
s = open(f).read()
s = s.replace("def pt_seg_lt(", '''def pt_rect(p, r):
    """== seg_rect(p, p, r): distance from a point to an axis rect (0 inside)."""
    x, y = p
    dx = r[0] - x if x < r[0] else (x - r[2] if x > r[2] else 0.0)
    dy = r[1] - y if y < r[1] else (y - r[3] if y > r[3] else 0.0)
    return math.hypot(dx, dy)


def pt_seg_lt(''', 1)
s = s.replace("seg_rect(p, p, rect)", "pt_rect(p, rect)")
open(f, "w").write(s)
