"""E244 part A: blocker + class for connections laid ALONE but not in SEQUENCE (DE arm)."""
import json, re, math, collections
D = 'runs/builder/e241DE/'
t = json.load(open(D + 'trace.json'))
rep = {str(b['bus']): b for b in json.load(open(D + 'plan/spine_report.json'))}
txt = open(D + 'sequence.kicad_pcb').read()
nets = {int(a): b for a, b in re.findall(r'\(net (\d+) "([^"]*)"\)', txt)}
segs = []
vias = []
for m in re.finditer(r'\n\t\(segment\n(.*?)\n\t\)', txt, re.S):
    s = m.group(1)
    st = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', s)
    en = re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', s)
    w = float(re.search(r'\(width ([-\d.]+)\)', s).group(1))
    ly = re.search(r'\(layer "([^"]+)"\)', s).group(1)
    n = int(re.search(r'\(net (\d+)\)', s).group(1))
    segs.append((float(st.group(1)), float(st.group(2)), float(en.group(1)), float(en.group(2)), w, ly, nets[n], 'locked' in s))
for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', txt, re.S):
    s = m.group(1)
    a = re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', s)
    sz = float(re.search(r'\(size ([-\d.]+)\)', s).group(1))
    n = int(re.search(r'\(net (\d+)\)', s).group(1))
    vias.append((float(a.group(1)), float(a.group(2)), sz, nets[n]))


def dps(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - x1 - u * dx, py - y1 - u * dy)


def spine_d(bus, p):
    sp = rep[bus].get('spine') or []
    best = 1e9
    for a, b in zip(sp, sp[1:]):
        best = min(best, dps(p[0], p[1], a[0], a[1], b[0], b[1]))
    return best


def segint(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def cross(b1, b2):
    s1 = rep[b1].get('spine') or []
    s2 = rep[b2].get('spine') or []
    for a, b in zip(s1, s1[1:]):
        for c, d in zip(s2, s2[1:]):
            if segint(a[:2], b[:2], c[:2], d[:2]) and a[2] == c[2]:
                return True
    return False


bnets = {}
for x in t['sequence']:
    bnets.setdefault(str(x['bundle']), set()).add(x['net'])
rows = []
for i, (s, a) in enumerate(zip(t['sequence'], t['alone'])):
    if not (a['laid'] and not s['laid']):
        continue
    bd = s['designer_block']
    own = str(s['bundle'])
    net = s['net']
    if not bd:
        rows.append((i, own, net, None))
        continue
    p = bd['at']
    ly = bd['layer']
    c = []
    for g in segs:
        if g[6] == net or g[5] != ly:
            continue
        c.append((dps(p[0], p[1], *g[:4]) - g[4] / 2, 'seg', g[6], g[7], g[:4]))
    for v in vias:
        if v[3] == net:
            continue
        c.append((math.hypot(p[0] - v[0], p[1] - v[1]) - v[2] / 2, 'via', v[3], True, v[:2]))
    c.sort(key=lambda z: z[0])
    d0, kind, bn, lk, geo = c[0]
    if kind == 'seg':
        mid = ((geo[0] + geo[2]) / 2, (geo[1] + geo[3]) / 2)
    else:
        mid = geo
    owners = [b for b in bnets if bn in bnets[b] and b != own and b in rep and rep[b].get('spine')]
    ow = min(owners, key=lambda b: spine_d(b, mid)) if owners else None
    if ow is None:
        cl = 'LEG/SINGLE'
        d_ow = None
    else:
        d_ow = spine_d(ow, mid)
        hw = rep[ow]['n'] * 0.5 / 2 + 1.5
        if d_ow > hw:
            cl = 'WANDER'
        elif own in rep and rep[own].get('spine') and cross(own, ow):
            cl = 'CROSS'
        else:
            cl = 'SHARE'
    rows.append((i, own, net, (round(d0, 2), kind, bn, ow, None if d_ow is None else round(d_ow, 1), cl,
                               'own_d', round(spine_d(own, p), 1) if own in rep and rep[own].get('spine') else None)))
for r in rows:
    print(r)
print(collections.Counter(r[3][5] if r[3] else 'none' for r in rows), len(rows))
