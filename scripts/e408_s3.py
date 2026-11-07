import json, re, os
R = 'runs/builder/e408/run'
O = 'runs/builder/e408/s3'
os.makedirs(O, exist_ok=True)
B = {'p8000': 'P8000', 'pslab': 'PSLab'}
PLAN = {'P8000': 'a022b397586ae356', 'PSLab': '5f39e772e6620e08'}
SEG = re.compile(r'\(segment\s+\(start ([\d.\-]+) ([\d.\-]+)\)\s+\(end ([\d.\-]+) ([\d.\-]+)\)\s+\(width ([\d.]+)\)\s+\(layer "([^"]+)"\)\s+\(net (\d+)\)')


def segs(path):
    t = open(path).read()
    names = dict((int(a), b) for a, b in re.findall(r'\(net (\d+) "([^"]*)"\)', t))
    return [(names.get(int(n), n), l, float(a), float(b), float(c), float(d))
            for a, b, c, d, w, l, n in SEG.findall(t)]


def key(s):
    n, l, a, b, c, d = s
    p = sorted([(round(a, 2), round(b, 2)), (round(c, 2), round(d, 2))])
    return (n, l, p[0], p[1])


def length(ss):
    return sum(((s[4] - s[2]) ** 2 + (s[5] - s[3]) ** 2) ** .5 for s in ss)


def covered(s, ss, tol=0.1):
    n, l, a, b, c, d = s
    L = max(((c - a) ** 2 + (d - b) ** 2) ** .5, 1e-9)
    m = max(int(L / 0.25), 1)
    cand = [t for t in ss if t[1] == l]
    for i in range(m + 1):
        x = a + (c - a) * i / m
        y = b + (d - b) * i / m
        ok = False
        for t in cand:
            ax, ay, bx, by = t[2:]
            dx, dy = bx - ax, by - ay
            q = dx * dx + dy * dy
            u = 0 if q == 0 else max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / q))
            if ((ax + u * dx - x) ** 2 + (ay + u * dy - y) ** 2) ** .5 <= tol:
                ok = True
                break
        if not ok:
            return False
    return True


s2 = open('runs/builder/e408/s2.md').read()
res = {}
for d, lab in B.items():
    plan = json.load(open('data/trunks-e408/%s.json' % PLAN[lab]))
    nets = set(re.findall(r'\| %s \| (\S+) \| True' % lab, s2))
    ps = [(s['net'], s['layer'], s['a'][0], s['a'][1], s['b'][0], s['b'][1])
          for s in plan['segments'] if s['net'] in nets]
    row = {'planned_nets': len(nets), 'plan_mm': round(length(ps), 1), 'plan_segs': len(ps)}
    for st in ['01-import', '02-legalize', '03-reroute', '05-stitch', '06-fallback', '07-fr-ripup', '17-retry', '19-last_pass', 'FINAL']:
        p = '%s/%s/routed.kicad_pcb' % (R, d) if st == 'FINAL' else '%s/%s/stages/%s.kicad_pcb' % (R, d, st)
        if not os.path.exists(p):
            continue
        ss = [s for s in segs(p) if s[0] in nets]
        k = set(key(s) for s in ss)
        kept = [s for s in ps if covered(s, ss)]
        row[st] = {'net_mm': round(length(ss), 1), 'plan_mm_kept': round(length(kept), 1),
                   'plan_segs_kept': len(kept)}
    res[lab] = row
json.dump(res, open(O + '/kept.json', 'w'), indent=1)
print(json.dumps(res))
