import sys
sys.path.insert(0, ".")
from eval import sexpr, geom
t = sexpr.parse_file(sys.argv[1]); x, y, r = map(float, sys.argv[2:5])
for c in geom.copper(t):
    if any(abs(a - x) < r and abs(b - y) < r for a, b in geom.copper_points(c)):
        l = sexpr.find(c, "layer"); w = sexpr.find(c, "width")
        print(sexpr.head(c), geom.copper_points(c), l[1] if l else "", w[1] if w else "")
for p in geom.pads(t):
    if abs(p.x - x) < r and abs(p.y - y) < r: print("pad", p.ref, p.net, p.x, p.y, p.w, p.h, p.layers)
