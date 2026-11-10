import json, re, sys, math, collections
R = 'runs/builder/e492/'
plan = json.load(open(R + 'plans/O/1efb10c525127ea8.json'))['segments']
pts = [((s['a'][0] + s['b'][0]) / 2, (s['a'][1] + s['b'][1]) / 2, s['net']) for s in plan if 'KK' in s['net']]
grid = collections.defaultdict(list)
for x, y, n in pts:
    grid[(int(x), int(y))].append((x, y, n))

def hit(x, y):
    return _hit(x, -y)

def _hit(x, y):
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for px, py, n in grid.get((int(x) + dx, int(y) + dy), ()):
                if abs(px - x) < 0.1 and abs(py - y) < 0.1:
                    return True
    return False

def scan_ses(txt, sc, out):
    nw = 0
    ev = [(m.start(), 'n', m.group(1)) for m in re.finditer(r'\(net\s+"?([^"\n()]+?)"?\s*\n', txt)]
    ev += [(m.start(), 'p', m) for m in re.finditer(r'\(path\s+(\S+)\s+([-\d.]+)\s+([-\d. \n\t]+)\)', txt)]
    ev.sort(key=lambda e: e[0])
    net = '?'
    for _, k, v in ev:
        if k == 'n':
            net = v; continue
        c = [float(x) * sc for x in v.group(3).split()]
        nw += 1
        L = 0.0; h = 0
        for i in range(0, len(c) - 2, 2):
            x0, y0, x1, y1 = c[i:i + 4]
            L += math.hypot(x1 - x0, y1 - y0)
            if hit((x0 + x1) / 2, (y0 + y1) / 2): h += 1
        o = out['KK' + net.split('KK')[-1] if 'KK' in net else 'other']
        o[0] += 1; o[1] += L; o[2] += h; o[3]['ses'] += 1
    return nw, {k: (v[0], round(v[1], 1), v[2], dict(v[3])) for k, v in out.items()}

def scan(path):
    txt = open(path).read()
    # unit scale
    m = re.search(r'\(resolution\s+(\w+)\s+(\d+)\)', txt)
    unit, res = m.group(1), int(m.group(2))
    sc = {'um': 1e-3, 'mm': 1.0, 'mil': 0.0254, 'inch': 25.4}[unit] / res
    if path.endswith('.dsn'): sc *= 10  # DSN values are written in um despite the header
    out = collections.defaultdict(lambda: [0, 0.0, 0, collections.Counter()])
    nw = 0
    if path.endswith('.ses'):
        return scan_ses(txt, sc, out)
    # wire blocks: (wire (path L w x y x y ...) (net N) (type T))
    for mm in re.finditer(r'\(wire\s*\(path\s+(\S+)\s+([-\d.]+)\s+([-\d. \n\t]+)\)\s*(?:\(net\s+"?([^)"]+)"?\))?\s*(?:\(type\s+(\w+)\))?', txt):
        layer, w, co, net, typ = mm.groups()
        c = [float(v) * sc for v in co.split()]
        net = net or '?'
        nw += 1
        if not ('KK' in net or True):
            continue
        key = ('KK' + net.split('KK')[-1]) if 'KK' in net else None
        L = 0.0; h = 0
        for i in range(0, len(c) - 2, 2):
            x0, y0, x1, y1 = c[i:i + 4]
            L += math.hypot(x1 - x0, y1 - y0)
            if hit((x0 + x1) / 2, (y0 + y1) / 2): h += 1
        o = out[key or 'other']
        o[0] += 1; o[1] += L; o[2] += h; o[3][typ or 'none'] += 1
    return nw, {k: (v[0], round(v[1], 1), v[2], dict(v[3])) for k, v in out.items()}

for arm in 'OP':
    for f in sys.argv[1:]:
        p = R + arm + '/fr-work/' + f
        try:
            nw, o = scan(p)
        except Exception as e:
            print(arm, f, 'ERR', e); continue
        kk = {k: v for k, v in o.items() if k != 'other'}
        print(arm, f, 'wires', nw, 'other', o.get('other'), 'KK', kk)
