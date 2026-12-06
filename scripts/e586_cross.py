"""E586: straight-line connection crossings v placer HPWL cost per layout. Offline. Run with system python3 (pcbnew)."""
import json, os, re, itertools
import numpy as np
import pcbnew
R = 'runs/'
PW = re.compile(r'(^|/)(\+|-)?(\d+V\d*|\d*V\d+|[AD]?GND\w*|VCC\w*|VDD\w*|VSS\w*|VBUS\w*|VEE\w*|PGND|GNDA|GNDD|V\+|V-)$', re.I)
EXG = 'OpenHardwareExG_Shield_OpenHardwareExG_Shield'


def load(path):
    b = pcbnew.LoadBoard(path)
    nets = dict()
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        for p in fp.Pads():
            n = p.GetNetname()
            if not n:
                continue
            c = p.GetPosition()
            nets.setdefault(n, []).append((ref, c.x / 1e6, c.y / 1e6))
    return nets


def mst(pts):
    n = len(pts)
    if n < 2:
        return []
    e = []
    d = dict()
    for i in range(1, n):
        d[i] = (np.hypot(pts[i][1] - pts[0][1], pts[i][2] - pts[0][2]), 0)
    while d:
        i = min(d, key=lambda k: d[k][0])
        w, j = d.pop(i)
        e.append((j, i))
        for k in d:
            w2 = np.hypot(pts[k][1] - pts[i][1], pts[k][2] - pts[i][2])
            if w2 < d[k][0]:
                d[k] = (w2, i)
    return e


def ccw(a, b, c):
    return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])


def cross(s, t):
    a, b = s
    c, d = t
    if a == c or a == d or b == c or b == d:
        return False
    return ccw(a, c, d) * ccw(b, c, d) < -1e-12 and ccw(a, b, c) * ccw(a, b, d) < -1e-12


def measure(path):
    nets = load(path)
    segs = []
    hp = 0.0
    for n, pts in nets.items():
        if len(pts) >= 2:
            a = np.array([(x, y) for _, x, y in pts])
            hp += np.ptp(a[:, 0]) + np.ptp(a[:, 1])
        if PW.search(n) or len(pts) > 12 or len(pts) < 2:
            continue
        for i, j in mst(pts):
            p, q = pts[i], pts[j]
            if (p[1], p[2]) == (q[1], q[2]):
                continue
            segs.append((n, (p[1], p[2]), (q[1], q[2]), p[0], q[0]))
    nx = 0
    part = dict()
    for s, t in itertools.combinations(segs, 2):
        if s[0] == t[0]:
            continue
        if cross((s[1], s[2]), (t[1], t[2])):
            nx += 1
            for r in {s[3], s[4], t[3], t[4]}:
                part[r] = part.get(r, 0) + 1
    return dict(cross=nx, conns=len(segs), per_conn=nx / max(len(segs), 1), hpwl=hp, part=part)


if __name__ == '__main__':
    tab = dict()
    for l in open(R + 'e585/table.md'):
        c = [x.strip() for x in l.split('|')[1:-1]]
        if len(c) > 3 and c[1].isdigit() and c[0] != 'TOTAL':
            tab[c[0]] = (int(c[1]), int(c[2]), int(c[3]))
    full = [b for b in os.listdir(R + 'e581/out/r1') if not b.startswith(('exg', 'bobc-'))]
    res = dict()
    for short, (o, d, g) in tab.items():
        b = [k for k in full if k.startswith(short)][0]
        res[b] = dict(opens_o=o, opens_d=d, gap=g,
                      ours=measure(R + 'e581/out/r1/%s/ours/placed.kicad_pcb' % b),
                      des=measure(R + 'e580/out/r1/%s/designer/placed.kicad_pcb' % b))
    own = dict(e575r1=(28, R + 'e575/out/A/r1/%s/placed.kicad_pcb' % EXG),
               e581=(30, R + 'e581/out/r1/%s/ours/placed.kicad_pcb' % EXG),
               e584ours=(46, R + 'e584/arms/exg-u1-ours/placed.kicad_pcb'),
               e584near=(34, R + 'e584/arms/exg-u1-near/placed.kicad_pcb'),
               designer=(11, R + 'e580/out/r1/%s/designer/placed.kicad_pcb' % EXG))
    exgr = dict()
    for k, v in own.items():
        exgr[k] = dict(opens=v[0], **measure(v[1]))
    bob = dict(ours=dict(opens=28, **measure(R + 'e581/out/r1/bobc_matrix_clock/ours/placed.kicad_pcb')),
               turned=dict(opens=26, **measure(R + 'e584/arms/bobc-turned/placed.kicad_pcb')))
    json.dump(dict(res=res, exg=exgr, bobc=bob), open(R + 'e586/raw.json', 'w'))
    print('ok', len(res))
