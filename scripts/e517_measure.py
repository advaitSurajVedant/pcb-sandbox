"""E517 s1: designer layers on D7-X4 / D5-X4 (P8000) and bare-board corridor width along D5-X4 path. No job."""
import sys, json, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.argv = sys.argv[:1]
import e516_check as C
L = C.L; B = L.B; bun = L.bun
OUTD = L.ROOT / 'runs/builder/e517/s1'
OUTD.mkdir(parents=True, exist_ok=True)
segs, vias = C.designer_copper()
out = {}


def pads_at(net):
    return [(p[0], p[1]) for p in B['pads'] if p[7] == C.nid[net]]


def near(pt, lst, r=0.9):
    return any(math.hypot(pt[0] - q[0], pt[1] - q[1]) <= r for q in lst)


rows = {}
for bi in (3, 1):
    b = bun[bi]
    tab = []
    for n in b['nets']:
        ss = [s for s in segs if s['net'] == n]
        vv = [v for v in vias if v['net'] == n]
        mm = [0.0, 0.0]
        for s in ss:
            mm[s['layer']] += math.hypot(s['x2'] - s['x1'], s['y2'] - s['y1'])
        pads = pads_at(n)
        ch = []
        for s in ss:
            for e in ((s['x1'], s['y1']), (s['x2'], s['y2'])):
                if any(t['layer'] != s['layer'] and any(math.hypot(e[0] - f[0], e[1] - f[1]) < .02 for f in ((t['x1'], t['y1']), (t['x2'], t['y2']))) for t in ss):
                    ch.append((round(e[0], 1), round(e[1], 1)))
        ch = sorted(set(ch))
        kind = ['pad' if near(c, pads) else ('via' if near(c, [(v['x'], v['y']) for v in vv], .4) else '?') for c in ch]
        ends = {}
        k_i = b['nets'].index(n)
        for k, e in (('a', b['ends_a'][k_i]), ('b', b['ends_b'][k_i])):
            ends[k] = sorted({s['layer'] for s in ss if min(math.hypot(s['x1'] - e[0], s['y1'] - e[1]), math.hypot(s['x2'] - e[0], s['y2'] - e[1])) < 0.9})
        tab.append(dict(net=n, mm_F=round(mm[0], 1), mm_B=round(mm[1], 1), nsegs=len(ss), nvias=len(vv), end_a=ends['a'], end_b=ends['b'], changes=list(zip(ch, kind))))
    rows[bi] = tab
    cr = []
    for i, n1 in enumerate(b['nets']):
        for n2 in b['nets'][i + 1:]:
            for s in segs:
                if s['net'] != n1:
                    continue
                for t in segs:
                    if t['net'] == n2 and C.cross((s['x1'], s['y1']), (s['x2'], s['y2']), (t['x1'], t['y1']), (t['x2'], t['y2'])):
                        cr.append((n1, n2, s['layer'], t['layer'], round((s['x1'] + s['x2']) / 2, 1), round((s['y1'] + s['y2']) / 2, 1)))
    out[f'cross_{bi}'] = dict(n=len(cr), same_layer=sum(1 for c in cr if c[2] == c[3]), list=cr[:30])
out['tables'] = rows

b = bun[1]
W = L.W


def free(x, y, dx, dy, layer, own):
    nx, ny = -dy, dx
    res = []
    for sgn in (1, -1):
        d = 0.0
        while d < 6:
            px, py = x + sgn * nx * d, y + sgn * ny * d
            hit = any(((p[6] >> layer) & 1) and p[7] not in own and abs(p[0] - px) < 6 and abs(p[1] - py) < 6 and L.pad_gap_pt(p, px, py) <= 0 for p in B['pads'])
            if hit:
                break
            d += 0.05
        res.append(d)
    return res


own = {C.nid[n] for n in b['nets']}
mid = b['nets'][len(b['nets']) // 2]
prof = []
for s in segs:
    if s['net'] != mid:
        continue
    Ln = math.hypot(s['x2'] - s['x1'], s['y2'] - s['y1'])
    if Ln < 1e-6:
        continue
    dx, dy = (s['x2'] - s['x1']) / Ln, (s['y2'] - s['y1']) / Ln
    k = max(1, int(Ln / 0.5))
    for i in range(k):
        t = (i + .5) * Ln / k
        prof.append((s['x1'] + dx * t, s['y1'] + dy * t, s['layer'], dx, dy))
res = []
for (x, y, ly, dx, dy) in prof:
    row = {}
    for lay in (0, 1):
        a, c = free(x, y, dx, dy, lay, own)
        g = a + c
        for clr in (0.15, 0.2):
            row[f'L{lay}_c{clr}'] = max(0, int((g - clr) // (W + clr)))
        row[f'gap{lay}'] = round(g, 2)
    row.update(x=round(x, 1), y=round(y, 1), dl=ly)
    res.append(row)
out['corridor_wire'] = mid
out['corridor_n'] = len(res)
out['min_L0'] = min(r['L0_c0.15'] for r in res)
out['min_L1'] = min(r['L1_c0.15'] for r in res)
out['min_best'] = min(max(r['L0_c0.15'], r['L1_c0.15']) for r in res)
out['min_sum'] = min(r['L0_c0.15'] + r['L1_c0.15'] for r in res)
out['min_best_c02'] = min(max(r['L0_c0.2'], r['L1_c0.2']) for r in res)
out['worst'] = sorted(res, key=lambda r: max(r['L0_c0.15'], r['L1_c0.15']))[:12]
out['near_69_75'] = [r for r in res if 69 <= r['x'] <= 75]
json.dump(out, open(OUTD / 'measure.json', 'w'), indent=1)
for bi in (3, 1):
    print('bundle', bi, bun[bi]['a'], bun[bi]['b'])
    for r in rows[bi]:
        print(r)
    c = out[f'cross_{bi}']
    print('cross', c['n'], 'same layer', c['same_layer'])
print({k: out[k] for k in ('corridor_n', 'min_L0', 'min_L1', 'min_best', 'min_sum', 'min_best_c02')})
