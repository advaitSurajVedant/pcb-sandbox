import re, math, json, collections, os
import numpy as np


class cKDTree:
    def __init__(self, a):
        self.a = np.asarray(a, float)
        self.lo = self.a.min(0) - 1e-9
        self.hi = self.a.max(0) + 1e-9

    def query(self, P):
        P = np.asarray(P, float)
        single = P.ndim == 1
        if single:
            P = P[None]
        ds = []
        ix = []
        for i in range(0, len(P), 64):
            q = P[i:i + 64]
            d = np.sqrt(((q[:, None, :] - self.a[None]) ** 2).sum(2))
            j = d.argmin(1)
            ds.append(d[np.arange(len(q)), j])
            ix.append(j)
        d = np.concatenate(ds)
        j = np.concatenate(ix)
        return (d[0], j[0]) if single else (d, j)
R = 'runs/builder/e492/'
import glob
plan = json.load(open(glob.glob(R + 'plans/O/*.json')[0]))
KK = ('KK0', 'KK1', 'KK2')
planned = {n: dict(polys=[]) for n in KK}
for sg in plan['segments']:
    if sg['net'][-3:] in KK and sg['layer'] == 'F.Cu':
        planned[sg['net'][-3:]]['polys'].append(('F.Cu', [tuple(sg['a']), tuple(sg['b'])]))
pts = []
dirs = []
for n in KK:
    for l, p in planned[n]['polys']:
        a, b = p
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L == 0:
            continue
        k = max(1, int(L / 0.1))
        d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for i in range(k + 1):
            t = i / k
            pts.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
            dirs.append(d)
pts = np.array(pts)
dirs = np.array(dirs)
tree = cKDTree(pts)


def tr(n):
    return np.array([pp for _, p in planned[n]['polys'] for pp in p])


d1, _ = cKDTree(tr('KK1')).query(tr('KK0'))
d2, _ = cKDTree(tr('KK2')).query(tr('KK1'))
pitch = min(float(np.median(d1)), float(np.median(d2)))
W = 1.5 * pitch
CELL = max(W, 0.5)
OCC = set(map(tuple, np.floor(pts / CELL).astype(int)))


def load(path):
    t = open(path).read()
    nets = dict((int(a), b) for a, b in re.findall(r'^\t\(net (\d+) "([^"]*)"\)', t, re.M))
    segs = []
    for m in re.finditer(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width [-\d.]+\)\s*\(layer "([^"]+)"\)\s*\(net (\d+)\)', t):
        x1, y1, x2, y2, l, n = m.groups()
        segs.append((float(x1), float(y1), float(x2), float(y2), l, nets.get(int(n), '?')))
    vias = []
    for m in re.finditer(r'\(via\s*\(at ([-\d.]+) ([-\d.]+)\)(.*?)\(net (\d+)\)', t, re.S):
        if ')\n\t(' in m.group(3):
            continue
        vias.append((float(m.group(1)), float(m.group(2)), nets.get(int(m.group(4)), '?')))
    return segs, vias


def analyse(path):
    segs, vias = load(path)
    out = collections.defaultdict(collections.Counter)
    kkl = collections.Counter()
    for x1, y1, x2, y2, l, n in segs:
        L = math.hypot(x2 - x1, y2 - y1)
        if L == 0:
            continue
        k = max(1, int(L / 0.1))
        dx, dy = (x2 - x1) / L, (y2 - y1) / L
        P = np.array([(x1 + (x2 - x1) * i / k, y1 + (y2 - y1) * i / k) for i in range(k + 1)])
        cx = np.floor(P / CELL).astype(int)
        near = np.array([any((a + i, b + j) in OCC for i in (-1, 0, 1) for j in (-1, 0, 1)) for a, b in cx])
        if not near.any():
            continue
        d = np.full(len(P), 1e9)
        idx = np.zeros(len(P), int)
        dd, ii = tree.query(P[near])
        d[near] = dd
        idx[near] = ii
        ins = d <= W
        if not ins.any():
            continue
        step = L / k
        if n[-3:] in KK:
            kkl[(n[-3:], l)] += float(ins.sum()) * step
            continue
        cr = np.abs(dirs[idx[ins]] @ np.array([dx, dy])) < 0.707
        out[n][l + ':cross'] += float(cr.sum()) * step
        out[n][l + ':along'] += float((~cr).sum()) * step
    nv = collections.Counter()
    for x, y, n in vias:
        if n[-3:] in KK:
            continue
        if tree.query(np.array([x, y]))[0] <= W:
            nv[n] += 1
    tot = collections.Counter()
    for n, c in out.items():
        tot[n] = sum(c.values())
    return out, tot, nv, kkl


if __name__ == '__main__':
    print('pitch', round(pitch, 2), 'W', round(W, 2), 'planned pts', len(pts))
    res = {}
    for arm in 'OP':
        out, tot, nv, kkl = analyse(R + arm + '/routed.kicad_pcb')
        top = [(n, round(v, 1), {k: round(x, 1) for k, x in out[n].items() if x}, nv.get(n, 0)) for n, v in tot.most_common(10)]
        lay = collections.Counter()
        for n, c in out.items():
            for k, v in c.items():
                lay[k] += v
        res[arm] = dict(nets=len(tot), mm=round(sum(tot.values()), 1), layers={k: round(v, 1) for k, v in lay.items() if v},
                        vias=sum(nv.values()), kk={a + '@' + b: round(v, 1) for (a, b), v in kkl.items()}, top=top)
        print(arm, json.dumps({k: res[arm][k] for k in ('nets', 'mm', 'layers', 'vias', 'kk')}))
    json.dump(res, open('runs/builder/e496/final.json', 'w'), indent=1)
    st = R + 'O/stages/'
    snaps = {}
    for f in sorted(os.listdir(st)):
        if not f.endswith('.kicad_pcb'):
            continue
        out, tot, nv, kkl = analyse(st + f)
        kkmm = sum(kkl.values())
        snaps[f] = dict(kk_corr=round(kkmm, 1), other=round(sum(tot.values()), 1), tot=dict(tot))
        print(f, 'KK_in_corridor', round(kkmm, 1), 'other_mm', round(sum(tot.values()), 1), 'nets', len(tot))
    json.dump(snaps, open('runs/builder/e496/snaps.json', 'w'))
