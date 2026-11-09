"""E485 s1: build our KK0/KK1/KK2 one-layer plan (router/e485/bus_plan.py), corridor width + crossers table. No job.
usage: python3 scripts/e485_s1.py [layer] [pitch]   -> data/trunks-e485/<key>.json, runs/builder/e485/s1_tab_<layer>_<pitch>.json
then: python3 scripts/e485_run.py  (unchanged checker e481_s2 pointed at data/trunks-e485)"""
import json, sys, math, pathlib, importlib.util
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.e485.bus_plan import plan_bus
layer = sys.argv[1] if len(sys.argv) > 1 else 'F.Cu'
pitch = float(sys.argv[2]) if len(sys.argv) > 2 else 0.9
sp = importlib.util.spec_from_file_location('autopsy', R / 'tools/autopsy.py'); ap = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = ap; sp.loader.exec_module(ap)
W = R / 'runs/builder/e478/s3/work/B-aleste/input.kicad_pcb'
b = ap.parse_board(W); nm = b['nets']
KK = ['/Clocks & CRTC/KK0', '/Clocks & CRTC/KK1', '/Clocks & CRTC/KK2']
key = '1efb10c525127ea8'
plan = json.load(open(R / ('data/trunks-e478/%s.json' % key)))
pins = {}
for n in KK:
    ps = sorted([(p[0], p[1]) for p in b['pads'] if nm[p[7]] == n], key=lambda q: q[1], reverse=True)  # start = low (y 189), end = y 69.85
    far = (222.25, 69.85) if n.endswith('KK0') else (224.79, 69.85) if n.endswith('KK1') else (229.87, 69.85)  # the bus's far connector (E478 plan chain ends)
    pins[n] = (ps[0], min(ps, key=lambda q: math.dist(q, far)))
segs, info = plan_bus(plan, KK, pins, layer, pitch)
other = [s for s in plan['segments'] if s.get('type') != 'fix']
out = {'stats': {}, 'segments': other + segs, 'vias': [], 'board_key': key, 'board': 'Aleste'}
(R / 'data/trunks-e485').mkdir(exist_ok=True)
json.dump(out, open(R / ('data/trunks-e485/%s.json' % key), 'w'))
cen, lo, hi = info['cen'], info['lo'], info['hi']
# ---- geometry helpers
def psd(p, a, c):
    dx, dy = c[0]-a[0], c[1]-a[1]; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L))
    return math.hypot(p[0]-a[0]-t*dx, p[1]-a[1]-t*dy)
def ss(a, c, d, e):
    def o(p, q, r): return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    if o(a, c, d)*o(a, c, e) < 0 and o(d, e, a)*o(d, e, c) < 0: return 0.0
    return min(psd(a, d, e), psd(c, d, e), psd(d, a, c), psd(e, a, c))
pads = [p for p in b['pads'] if nm[p[7]] not in KK and p[6] & (1 if layer == 'F.Cu' else 2)]
edge = [(b['edges'][0][i], b['edges'][0][i+1]) for i in range(0, len(b['edges'][0]), 2)]; edge.append(edge[0])
def obst(pt):  # distance from pt to nearest obstacle copper (other-net pad approx by circle, board edge)
    d = 1e9
    for p in pads:
        if abs(p[0]-pt[0]) > 8 or abs(p[1]-pt[1]) > 8: continue
        d = min(d, math.dist(pt, (p[0], p[1])) - max(p[2], p[3])/2)
    for i in range(len(edge)-1): d = min(d, psd(pt, edge[i], edge[i+1]))
    return d
CL = 0.2
# ---- corridor width per sample along the centreline (left+right clear distance minus clearances)
nrm = []
for i in range(len(cen)):
    a = cen[max(0, i-1)]; c = cen[min(len(cen)-1, i+1)]; L = math.dist(a, c) or 1
    nrm.append((-(c[1]-a[1])/L, (c[0]-a[0])/L))
rows = []
dense = []
for a, c in zip(cen[lo:hi], cen[lo+1:hi+1]):
    n_ = max(1, int(math.dist(a, c)/0.5))
    for k in range(n_): dense.append((a[0]+(c[0]-a[0])*k/n_, a[1]+(c[1]-a[1])*k/n_, (c[0]-a[0])/(math.dist(a, c) or 1), (c[1]-a[1])/(math.dist(a, c) or 1)))
HALF = pitch + 0.2          # outer wire edge from the centre line
for (x, y, ux, uy) in dense:
    left = right = 6.0
    for p in pads:
        dx, dy = p[0]-x, p[1]-y
        if abs(dx) > 8 or abs(dy) > 8: continue
        al = dx*ux+dy*uy; lat = -dx*uy+dy*ux; r = max(p[2], p[3])/2
        if abs(al) > r + 0.5: continue          # pad not abeam of this sample (0.5 = sample step)
        if lat >= 0: left = min(left, lat - r - CL)
        else: right = min(right, -lat - r - CL)
    for i in range(len(edge)-1):
        d_ = psd((x, y), edge[i], edge[i+1])
        if d_ < 6: left = min(left, d_ - CL); right = min(right, d_ - CL)  # edge side unknown: be strict (min of both)
    rows.append((x, y, left, right))
STR = [('70-82', 70, 82), ('98-100', 98, 100), ('122-146', 122, 146), ('147-166', 147, 166), ('171-201', 171, 201)]
need_c = 2*pitch + 0.4 + 2*CL   # 3 wires at this pitch, wire 0.4, clearance both outer sides
tab = {'layer': layer, 'pitch': pitch, 'need_mm_ours': round(need_c, 2), 'need_mm_designer': 2.84, 'lane_mm': info['len'], 'off': info['off'], 'stretch': {}}
def stat(sel):
    w = [r[2]+r[3] for r in sel]
    return {'n': len(w), 'min_total_width': round(min(w), 2) if w else None, 'p10_total': round(sorted(w)[len(w)//10], 2) if w else None,
            'in_place_short': sum(1 for r in sel if r[2] < HALF or r[3] < HALF),     # lane as planned: an outer wire has < clearance
            'total_short_vs_ours': sum(1 for x in w if x < 2*HALF),                 # no sideways shift could fit 3 wires at this pitch
            'total_short_vs_designer_2.84': sum(1 for x in w if x < 2.84)}
for nme, x0, x1 in STR: tab['stretch'][nme] = stat([r for r in rows if x0 <= r[0] <= x1])
tab['stretch']['rest'] = stat([r for r in rows if not any(x0 <= r[0] <= x1 for _, x0, x1 in STR)])
tab['stretch']['all'] = stat(rows)
# ---- crossers: other-net v64 wires on the bus layer within lane reach of the lane
lane = [(cen[i], cen[i+1]) for i in range(lo, hi)]
reach = pitch + 0.2 + 0.2 + 0.2     # lane outer wire edge + clearance + half of a 0.4 crosser wire
fin = ap.parse_board(R / 'runs/builder/e477/s4/work/A-aleste/routed.kicad_pcb')
other = [{'net': fin['nets'][tr[6]], 'layer': 'F.Cu' if tr[5] == 0 else 'B.Cu', 'w': tr[4], 'a': [tr[0], tr[1]], 'b': [tr[2], tr[3]]}
         for tr in fin['tracks'] if fin['nets'][tr[6]] and fin['nets'][tr[6]] not in KK]
oth_l = [s for s in other if s['layer'] == layer]
PADS_ALL = [p for p in b['pads']]
def pad_clear(pt, r, layer_):
    m = 1 if layer_ == 'F.Cu' else 2
    for p in PADS_ALL:
        if not p[6] & m or abs(p[0]-pt[0]) > 6 or abs(p[1]-pt[1]) > 6: continue
        if math.dist(pt, (p[0], p[1])) - max(p[2], p[3])/2 < r + CL: return False
    return True
def wire_clear(pt, r, net):
    for s in other:
        if s['net'] == net or abs(s['a'][0]-pt[0]) > 12 and abs(s['b'][0]-pt[0]) > 12: continue
        if psd(pt, s['a'], s['b']) < r + s['w']/2 + CL: return False
    for s in segs:
        if psd(pt, s['a'], s['b']) < r + s['w']/2 + CL: return False
    return True
cross = {}
for s in oth_l:
    d = min(ss(s['a'], s['b'], l[0], l[1]) for l in lane)
    if d <= reach:
        cross.setdefault(s['net'], []).append(s)
VR = 0.5
room = {}
for n, ss_ in cross.items():
    ok = False
    for s in ss_:
        # nearest lane point to the segment midpoint -> cross direction
        mx, my = (s['a'][0]+s['b'][0])/2, (s['a'][1]+s['b'][1])/2
        L = math.dist(s['a'], s['b']) or 1; ux, uy = (s['b'][0]-s['a'][0])/L, (s['b'][1]-s['a'][1])/L
        for k in range(0, 14):
            t = 1.6 + 0.4*k   # distance from mid on each side, clearing the corridor
            p1 = (mx-ux*t, my-uy*t); p2 = (mx+ux*t, my+uy*t)
            if all(pad_clear(p, VR, layer) and wire_clear(p, VR, n) for p in (p1, p2)) and \
               all(pad_clear((p1[0]+(p2[0]-p1[0])*j/10, p1[1]+(p2[1]-p1[1])*j/10), 0.2, 'B.Cu' if layer == 'F.Cu' else 'F.Cu') for j in range(11)):
                # lane clear of the via pair
                if all(min(psd(p, l[0], l[1]) for l in lane) > pitch + VR + CL for p in (p1, p2)):
                    ok = True; break
        if ok: break
    room[n] = ok
tab['crossers'] = {'nets': len(cross), 'with_room': sum(room.values()), 'no_room': [k for k, v in room.items() if not v]}
p = R / 'runs/builder/e485'; p.mkdir(parents=True, exist_ok=True)
json.dump(tab, open(p / ('s1_tab_%s_%s.json' % (layer, pitch)), 'w'), indent=1)
print(json.dumps({'layer': layer, 'pitch': pitch, 'segs': len(segs), 'lane_mm': info['len'], 'off': info['off'], 'all': tab['stretch']['all'], 'cross': tab['crossers']}))
