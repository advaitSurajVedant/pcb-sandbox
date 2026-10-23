import re
f = "router/bundle_core/stubs.py"
s = open(f).read()
s = s.replace('''    for e in ck.edges:
        if seg_seg(p, p, (e[0], e[1]), (e[2], e[3])) < ck.gap:
            return False
    for c, e, onet in ck.kept.get(layer, ()):
        need = ck.w + ck.c if onet != net else ck.w
        if seg_seg(p, p, c, e) < need - 1e-6:
            return False
    return True
''', '''    px, py = p
    for e in ck.edges:
        if pt_seg_lt(px, py, e[0], e[1], e[2], e[3], ck.gap):
            return False
    for c, e, onet in ck.kept.get(layer, ()):
        need = ck.w + ck.c if onet != net else ck.w
        if pt_seg_lt(px, py, c[0], c[1], e[0], e[1], need - 1e-6):
            return False
    return True
''')
s = s.replace('''def _pt_ok(''', '''def pt_seg_lt(px, py, ax, ay, bx, by, d):
    """seg_seg(p, p, a, b) < d, with an exact bounding-box early exit (distance >= d outside the box grown by d)."""
    if ax < bx:
        if px < ax - d or px > bx + d:
            return False
    elif px < bx - d or px > ax + d:
        return False
    if ay < by:
        if py < ay - d or py > by + d:
            return False
    elif py < by - d or py > ay + d:
        return False
    return seg_seg((px, py), (px, py), (ax, ay), (bx, by)) < d


def _pt_ok(''', 1)
open(f, "w").write(s)
