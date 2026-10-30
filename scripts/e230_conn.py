import json, glob, sys
sys.path.insert(0, '.')
import pcbnew

TOL = 150000
for f in sorted(glob.glob('runs/autopsy/fr-keepout@v40-e14-c2/*/*.json')):
    d = json.load(open(f))
    if not isinstance(d.get('list'), list):
        continue
    w = [o for o in d['list'] if o['class'] == 'walled']
    if not w:
        continue
    des = pcbnew.LoadBoard(d['designer'])
    print('BOARD', d['board'][8:40])
    for o in w:
        net = o['net']
        nodes = []  # (pos, kind, layer, w)
        par = {}

        def find(i):
            while par[i] != i:
                par[i] = par[par[i]]
                i = par[i]
            return i

        def union(i, j):
            par[find(i)] = find(j)

        pads = [p for p in des.GetPads() if p.GetNetname() == net]
        trs = [t for t in des.GetTracks() if t.GetNetname() == net]
        items = []
        for p in pads:
            items.append(('pad', p.GetPosition(), p.GetPosition(), None, 0))
        for t in trs:
            if t.GetClass() == 'PCB_VIA':
                items.append(('via', t.GetPosition(), t.GetPosition(), None, t.GetWidth()))
            else:
                items.append(('trk', t.GetStart(), t.GetEnd(), t.GetLayer(), t.GetWidth()))
        for i in range(len(items)):
            par[i] = i

        def near(a, b):
            return (a - b).EuclideanNorm() < TOL

        # tracks join endpoints; pads join track endpoints within pad extent (approx via 300k)
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a, b = items[i], items[j]
                if a[0] == 'pad' and b[0] == 'pad':
                    continue
                pa = [a[1], a[2]]
                pb = [b[1], b[2]]
                tol = 800000 if 'pad' in (a[0], b[0]) else TOL
                if any((x - y).EuclideanNorm() < tol for x in pa for y in pb):
                    union(i, j)
        pa = [i for i, it in enumerate(items) if it[0] == 'pad' and (it[1] - pcbnew.VECTOR2I(int(o['a'][0] * 1e6), int(o['a'][1] * 1e6))).EuclideanNorm() < 300000]
        pb = [i for i, it in enumerate(items) if it[0] == 'pad' and (it[1] - pcbnew.VECTOR2I(int(o['b'][0] * 1e6), int(o['b'][1] * 1e6))).EuclideanNorm() < 300000]
        ok = bool(pa and pb and find(pa[0]) == find(pb[0]))
        comp = find(pa[0]) if pa else None
        ws = sorted(set(it[4] / 1e6 for i, it in enumerate(items) if comp is not None and find(i) == comp and it[0] == 'trk'))
        nv = sum(1 for i, it in enumerate(items) if comp is not None and find(i) == comp and it[0] == 'via')
        print(' ', net, o['a'], o['b'], 'designer copper-joined:', ok, 'widths', ws, 'vias', nv)
