import json, re, glob
R = 'runs/autopsy/fr-keepout@v63-e14-c2/dev-v2-rs2/'
plans = {'pcbench__Aleste-520EX_aleste': '1efb10c525127ea8',
         'pcbench__karabas-nano_karabas-nano-revB': 'c82febb9497cd46e'}


def q(s):
    return s.strip('"')


def parse(path):
    t = open(path).read()
    names = {}
    for m in re.finditer(r'\(net (\d+) ("[^"]*"|[^\s)]+)\)', t):
        names.setdefault(m.group(1), q(m.group(2)))
    segs = {}
    vias = {}
    for m in re.finditer(r'\(segment \(start ([-\d.]+) ([-\d.]+)\) \(end ([-\d.]+) ([-\d.]+)\)[^\n]*?\(layer ([^)\s]+)\)[^\n]*?\(net (\d+)\)', t):
        n = names.get(m.group(6))
        segs.setdefault(n, []).append((float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), m.group(5)))
    for m in re.finditer(r'\(via \(at ([-\d.]+) ([-\d.]+)\)[^\n]*?\(net (\d+)\)', t):
        vias.setdefault(names.get(m.group(3)), []).append((float(m.group(1)), float(m.group(2))))
    return segs, vias


def ccw(a, b, c):
    return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])


def inter(s, t):
    a, b, c, d = (s[0], s[1]), (s[2], s[3]), (t[0], t[1]), (t[2], t[3])
    return ccw(a, c, d) * ccw(b, c, d) < 0 and ccw(a, b, c) * ccw(a, b, d) < 0


tot = {'trunk_only': 0, 'fr_only': 0, 'both': 0, 'none': 0}
cross = 0
tn = 0
out = open('runs/builder/e397/tally.md', 'w')
out.write('| board | net | blockers (T=trunk,F=FR) | class | designer layers | d.vias | blockers crossed in 2D by designer |\n|-|-|-|-|-|-|-|\n')
for f in sorted(glob.glob(R + 'pcbench__*.json')):
    d = json.load(open(f))
    b = d['board']
    w = [x for x in d['list'] if x.get('class') == 'wires']
    if not w:
        continue
    tr = set()
    if b in plans:
        tr = {s['net'] for s in json.load(open('data/trunks/%s.json' % plans[b]))['segments']}
    segs, vias = parse(d['designer'])
    for x in w:
        bl = x['blockers']
        lab = ['T' if n in tr else 'F' for n in bl]
        c = 'both' if 'T' in lab and 'F' in lab else 'trunk_only' if 'T' in lab else 'fr_only' if bl else 'none'
        tot[c] += 1
        ds = segs.get(x['net'], [])
        ls = sorted({s[4] for s in ds})
        nv = len(vias.get(x['net'], []))
        cr = [n for n in bl if any(inter(s, t) for s in ds for t in segs.get(n, []))]
        if 'T' in lab:
            tn += 1
            cross += bool(cr)
        out.write('| %s | %s | %s | %s | %s | %d | %d/%d |\n' % (b.split('_')[0][8:], x['net'], ' '.join(n + ':' + l for n, l in zip(bl, lab)), c, ','.join(ls), nv, len(cr), len(bl)))
out.write('\nTotals: %s; trunk-blocked %d, designer crossed >=1 trunk blocker in 2D: %d\n' % (tot, tn, cross))
out.close()
print(tot, tn, cross)
