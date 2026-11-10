"""Per arm: bus mm in SES, share lying on the input bus path (<=0.1 mm), vias, crosser mm. usage: e495_ses.py <toydir>"""
import re, sys, math, importlib.util
d = sys.argv[1]
spec = importlib.util.spec_from_file_location('toy', '/home/advait/pcb-sandbox/scripts/e495_toy.py')
bus_y = [20.0, 21.6, 23.2]
def path(y):
    return [(1, y), (10, y), (12, y + 0.5), (30, y + 0.5), (32, y), (41, y)]
def dist(p, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay
    t = max(0, min(1, ((p[0]-ax)*dx + (p[1]-ay)*dy) / (dx*dx + dy*dy)))
    return math.hypot(p[0]-ax-t*dx, p[1]-ay-t*dy)
def on_path(p, i):
    pts = path(bus_y[i])
    return min(dist(p, a, b) for a, b in zip(pts, pts[1:])) <= 0.1
for arm in ('none', 'chopped', 'long'):
    t = open(f'{d}/{arm}.ses').read()
    res = {}
    for m in re.finditer(r'\(net (\w+)\s*(.*?)\n      \)\n', t, re.S):
        n, body = m.groups()
        L = 0; kept = 0; vias = len(re.findall(r'\(via ', body)); layers = set()
        for w in re.finditer(r'\(path (\S+) \d+\s+([-\d.\s]+)\)', body):
            layers.add(w.group(1))
            c = [float(v) / 10000 for v in w.group(2).split()]
            c = [(x, -y) for x, y in zip(c[0::2], c[1::2])]
            for a, b in zip(c, c[1:]):
                l = math.hypot(b[0]-a[0], b[1]-a[1]); L += l
                if n.startswith('BUS') and on_path(((a[0]+b[0])/2, (a[1]+b[1])/2), int(n[3])): kept += l
        res[n] = (round(L, 1), round(kept, 1), vias, sorted(layers))
    print(arm, res)
