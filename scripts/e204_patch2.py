p='router/fr_keepout/e204_vias.py'
s=open(p).read()
a=s.index('def _rect_dist'); b=s.index('def _legal')
s=s[:a]+'''def _rect_dist(px, py, w, h, rot, x, y):
    """Distance from point (x, y) to a pad, by its bounding circle (pad rotation in the parsed rows is not reliable): conservative."""
    return max(0.0, math.hypot(x - px, y - py) - math.hypot(w, h) / 2)


'''+s[b:]
open(p,'w').write(s)
