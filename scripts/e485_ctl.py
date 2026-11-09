"""E485 s2 controls on the designer's KK0-2 (data/trunks-e484): (a) width table on the designer KK1 centreline and on
the designer bundle midline; (b) designer KK1 centreline + OUR construction (+-0.9 offsets, our fans) -> data/trunks-e485-D."""
import json, sys, math, pathlib, importlib.util
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.e485 import corridor as K
sp = importlib.util.spec_from_file_location('autopsy', R / 'tools/autopsy.py'); ap = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = ap; sp.loader.exec_module(ap)
b = ap.parse_board(R / 'runs/builder/e478/s3/work/B-aleste/input.kicad_pcb'); nm = b['nets']
KKN = ['/Clocks & CRTC/KK0', '/Clocks & CRTC/KK1', '/Clocks & CRTC/KK2']
kkid = {i for i, n in enumerate(nm) if n in KKN} if isinstance(nm, list) else {k for k, n in nm.items() if n in KKN}
key = '1efb10c525127ea8'
edge = [(b['edges'][0][i], b['edges'][0][i + 1]) for i in range(0, len(b['edges'][0]), 2)]; edge.append(edge[0])
C, x0, y0 = K.field(b['pads'], list(zip(edge, edge[1:])), (30, 240, 50, 196), 1, kkid, (220.3, 236.9, 36.17, 42.57))
dz = json.load(open(R / ('data/trunks-e484/%s.json' % key)))
S = {n: [s for s in dz['segments'] if s['net'] == n and s['layer'] == 'F.Cu' and s.get('type') == 'fix'] for n in KKN}
def samples(segs, st=0.25):
    out = []
    for s in segs:
        a, c = s['a'], s['b']; n = max(1, int(math.dist(a, c) / st))
        out += [(a[0] + (c[0] - a[0]) * k / n, a[1] + (c[1] - a[1]) * k / n) for k in range(n + 1)]
    return out
P = {n: [q for q in samples(S[n]) if 42 <= q[0] <= 226 and q[1] < 66] for n in KKN}  # top-edge F.Cu stretch only (fans/B.Cu legs excluded)
res = {'segments': {n[-3:]: len(S[n]) for n in KKN}}
# (a1) designer KK1 centreline, disk radius 1.3
c1 = [K.at(C, x0, y0, *q) for q in P[KKN[1]]]
res['a1_KK1_disk'] = {'samples': len(c1), 'min_half': round(min(c1), 2), 'below_1.3': sum(1 for v in c1 if v < 1.3)}
# (a2) designer bundle midline: mid of nearest KK0 and KK2 points to each KK1 sample; need half = half-span + 0.4
bad = []; ws = []
for q in P[KKN[1]]:
    q0 = min(P[KKN[0]], key=lambda r: math.dist(r, q)); q2 = min(P[KKN[2]], key=lambda r: math.dist(r, q))
    if math.dist(q0, q) > 3.5 or math.dist(q2, q) > 3.5: continue  # fan stretch where the nets are apart
    m = ((q0[0] + q2[0]) / 2, (q0[1] + q2[1]) / 2); half = math.dist(q0, q2) / 2 + 0.4
    cm = K.at(C, x0, y0, *m); ws.append((round(m[0], 1), round(cm, 2), round(half, 2)))
    if cm < half: bad.append(ws[-1])
res['a2_bundle_midline'] = {'samples': len(ws), 'fail': len(bad), 'min_clear_minus_need': round(min((c - h for _, c, h in ws), default=0), 2), 'fail_x_sample': bad[:6]}
json.dump(res, open(R / 'runs/builder/e485/s2_ctl.json', 'w'), indent=1)
print(json.dumps(res))
