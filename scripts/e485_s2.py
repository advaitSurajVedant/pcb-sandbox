"""E485 s2: corridor search (pins+obstacles only), build KK0-2 on it, write data/trunks-e485/<key>.json. No job.
usage: python3 scripts/e485_s2.py [T=1.3]   -> runs/builder/e485/s2_corr_<layer>.json + data/trunks-e485-<layer>/<key>.json
then:  python3 scripts/e485_run.py <tag> <dir>  (unchanged checker)"""
import json, sys, math, pathlib, importlib.util
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.e485 import corridor as K
from router.e485.bus_plan import _chain, _resample
T = float(sys.argv[1]) if len(sys.argv) > 1 else 1.3
sp = importlib.util.spec_from_file_location('autopsy', R / 'tools/autopsy.py'); ap = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = ap; sp.loader.exec_module(ap)
b = ap.parse_board(R / 'runs/builder/e478/s3/work/B-aleste/input.kicad_pcb'); nm = b['nets']
KKN = ['/Clocks & CRTC/KK0', '/Clocks & CRTC/KK1', '/Clocks & CRTC/KK2']
kkid = {i for i, n in enumerate(nm) if n in KKN} if isinstance(nm, list) else {k for k, n in nm.items() if n in KKN}
key = '1efb10c525127ea8'
FAR = {KKN[0]: (222.25, 69.85), KKN[1]: (224.79, 69.85), KKN[2]: (229.87, 69.85)}
pins = {}
for n in KKN:
    ps = [(p[0], p[1]) for p in b['pads'] if nm[p[7]] == n]
    pins[n] = (max(ps, key=lambda q: q[1]), min(ps, key=lambda q: math.dist(q, FAR[n])))
edge = [(b['edges'][0][i], b['edges'][0][i + 1]) for i in range(0, len(b['edges'][0]), 2)]; edge.append(edge[0])
BOX = (30, 240, 50, 196)
KEEP = (220.3, 236.9, 36.17, 42.57)
src = tuple(sum(pins[n][0][k] for n in KKN) / 3 for k in (0, 1)); dst = tuple(sum(pins[n][1][k] for n in KKN) / 3 for k in (0, 1))
SIDE = sys.argv[2] if len(sys.argv) > 2 else 'below'
def _fans(end):
    def f(q):
        if end == 0 and q[1] >= src[1]: return False
        if end == 1 and q[1] <= dst[1]: return False
        return all(K.clear_line(C, x0, y0, q, pins[n][end], 0.45) for n in KKN)
    return f
SOK = _fans(0); DOK = _fans(1)
res = {}
for layer, mask in (('F.Cu', 1), ('B.Cu', 2)):
    C, x0, y0 = K.field(b['pads'], list(zip(edge, edge[1:])), BOX, mask, kkid, KEEP if layer == 'F.Cu' else None)
    # widest clearance that still connects (diagnostic): bisect T
    lo, hi, best = 0.3, 4.0, None
    for _ in range(7):
        mid = (lo + hi) / 2
        p, _ = K.search(C, x0, y0, src, dst, mid, ring=(3.5, 5), stride=3, src_ok=SOK, dst_ok=DOK)
        if p: lo, best = mid, p
        else: hi = mid
    cen, _ = K.search(C, x0, y0, (src[0], src[1]), dst, T, ring=(3.5, 5), stride=2, src_ok=SOK, dst_ok=DOK)
    r = {'layer': layer, 'widest_half_width_connecting': round(lo, 2), 'T': T}
    if cen:
        r['bottleneck_half'] = round(K.bottleneck(C, x0, y0, cen), 2)
        r['len_mm'] = round(sum(math.dist(a, c) for a, c in zip(cen, cen[1:])), 1); r['verts'] = len(cen)
        segs, info = K.bundle(cen, KKN, pins, layer)
        r['twist'] = info['twist']; r['order_start'] = [n[-3:] for n in info['order_start']]; r['order_end'] = [n[-3:] for n in info['order_end']]
        d = pathlib.Path(R / ('data/trunks-e485-' + layer[0])); d.mkdir(exist_ok=True)
        json.dump({'stats': {}, 'segments': segs, 'vias': [], 'board_key': key, 'board': 'Aleste'}, open(d / (key + '.json'), 'w'))
        r['segs'] = len(segs); r['cen'] = [(round(x, 2), round(y, 2)) for x, y in cen]
    res[layer] = r
    # control (a): designer KK1 centreline through the same field
    if layer == 'F.Cu':
        dz = json.load(open(R / ('data/trunks-e484/%s.json' % key)))
        s1 = [s for s in dz['segments'] if s['net'] == KKN[1] and s['layer'] == 'F.Cu']
        poly = _chain(s1, pins[KKN[1]][0])
        res['designer_KK1_F'] = {'verts': len(poly), 'min_half_clear': round(K.bottleneck(C, x0, y0, poly), 2),
                                  'frac_below_1.3': round(sum(1 for q in _resample(poly, 0.25) if K.at(C, x0, y0, *q) < 1.3) / len(_resample(poly, 0.25)), 3)}
pathlib.Path(R / 'runs/builder/e485').mkdir(parents=True, exist_ok=True)
json.dump(res, open(R / 'runs/builder/e485/s2_corr.json', 'w'), indent=1)
print(json.dumps({k: ({kk: v for kk, v in r.items() if kk != 'cen'}) for k, r in res.items()}))
