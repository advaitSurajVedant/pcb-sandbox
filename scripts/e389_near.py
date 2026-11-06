import sys
sys.path.insert(0, ".")
from router.fr_keepout import snap_ends as S
t = open(sys.argv[1]).read()
x0, y0 = float(sys.argv[2]), float(sys.argv[3])
r = S._pads(t)
for k, v in r[0].items():
    for q in v:
        if abs(q[0] - x0) < 900 and abs(q[1] - y0) < 900:
            print(k, q)
