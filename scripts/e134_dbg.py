"""E134: why is the first wire walled? lift the window, then list items within R mm of the endpoint."""
import glob, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e134_relay as R
short, net, pt = sys.argv[1], sys.argv[2], (float(sys.argv[3]), float(sys.argv[4]))
a = json.load(open([x for x in glob.glob(R.AUT + "pcbench__*.json") if R.NAMES[short] in x][0]))
src = R.ROOT + "/" + a["routed"]
base = R.pcbnew.LoadBoard(src)
R.STUBS.update(R.stubs(base))
m = R.Model(src, R.SCALE, R.CMIN, None)
print("w,c,cell", m.w, m.c, m.cell)
rows = []
for i, it in enumerate(m.items):
    g = it[2]
    if it[0] == "pad":
        d = max(0, g[0] - pt[0], pt[0] - g[2]) ** 2 + max(0, g[1] - pt[1], pt[1] - g[3]) ** 2
        d = math.sqrt(d)
    elif it[0] == "via":
        d = math.dist(g, pt) - it[4]
    else:
        (x1, y1), (x2, y2) = g
        dx, dy = x2 - x1, y2 - y1
        L = dx * dx + dy * dy or 1e-9
        t = max(0, min(1, ((pt[0] - x1) * dx + (pt[1] - y1) * dy) / L))
        d = math.dist((x1 + t * dx, y1 + t * dy), pt) - it[4]
    if d < 0.6:
        rows.append((round(d, 3), it[0], it[3], it[1]))
for r in sorted(rows)[:14]:
    print(r)
