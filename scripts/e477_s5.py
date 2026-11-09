"""E477 s5: unit check + designer crosser-layer table at the Aleste D65-D79 lane. usage: python3 scripts/e477_s5.py
Out: runs/builder/e477/s5/table.json, table.tsv, summary.json (printed: one line)."""
import json, sys, math, pathlib, subprocess, importlib.util
R = pathlib.Path('.')
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py'); a = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = a; sp.loader.exec_module(a)
O = R / 'runs/builder/e477/s5'; O.mkdir(parents=True, exist_ok=True)
W = R / 'runs/builder/e477/s4/work'
KK = ['/Clocks & CRTC/KK0', '/Clocks & CRTC/KK1', '/Clocks & CRTC/KK2']
NEAR = 3.0   # via within this of the lane
CROSS = 0.6  # crossing = segment within this of a lane segment (2D)


def seg_d(p, s):
    dx, dy = s[2] - s[0], s[3] - s[1]
    L2 = dx * dx + dy * dy
    t = 0 if L2 < 1e-12 else max(0, min(1, ((p[0] - s[0]) * dx + (p[1] - s[1]) * dy) / L2))
    return math.hypot(p[0] - s[0] - t * dx, p[1] - s[1] - t * dy)


def seg_seg(s, t):
    # min distance between segments (crossing -> 0)
    def ccw(a, b, c): return (c[1] - a[1]) * (b[0] - a[0]) > (b[1] - a[1]) * (c[0] - a[0])
    A, B, C, D = s[:2], s[2:4], t[:2], t[2:4]
    if ccw(A, C, D) != ccw(B, C, D) and ccw(A, B, C) != ccw(A, B, D):
        return 0.0
    return min(seg_d(A, t), seg_d(B, t), seg_d(C, s), seg_d(D, s))


def load(p):
    b = a.parse_board(pathlib.Path(p))
    segs = {}
    for tr in b['tracks']:
        nm = b['nets'][tr[6]]
        if nm: segs.setdefault(nm, []).append(tr[:6])
    vias = {}
    for v in b['vias']:
        nm = b['nets'][v[4]]
        if nm: vias.setdefault(nm, []).append((v[0], v[1]))
    return b, segs, vias


def analyse(path, lanewires=None):
    b, segs, vias = load(path)
    lane = [s for n in KK for s in segs.get(n, [])]
    res = {}
    for nm, ss in segs.items():
        if nm in KK: continue
        hit = [(s, t) for s in ss for t in lane if min(s[0], s[2], t[0], t[2]) - CROSS < max(s[0], s[2], t[0], t[2]) and seg_seg(s, t) <= CROSS]
        if not hit: continue
        res[nm] = dict(layers=sorted({s[5] for s, t in hit}), lane_layers=sorted({t[5] for s, t in hit}),
                       pts=[((s[0] + s[2]) / 2, (s[1] + s[3]) / 2) for s, t in hit][:1])
    allv = [(nm, v) for nm, vs in vias.items() for v in vs]
    laneV = [(nm, v) for nm, v in allv if min(seg_d(v, t) for t in lane) <= NEAR] if lane else []
    for nm, r in res.items():
        mine = [v for n, v in laneV if n == nm]
        r['via_near'] = bool(mine)
        r['row'] = False
        if mine:
            v = mine[0]
            r['row'] = sum(1 for n, w in laneV if n != nm and math.hypot(w[0] - v[0], w[1] - v[1]) <= 2.5) >= 1
    return b, segs, res, lane


def opens(path, inp):
    r = a.autopsy(str(path), str(inp), None)
    return {o['net']: o.get('cause') or o.get('class') for o in r['list']}, r


des_b, des_segs, des, des_lane = analyse(R / 'runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb')
inp = W / 'A-aleste/input.kicad_pcb'
fin = {}
for arm in 'AB':
    p = W / (arm + '-aleste/routed.kicad_pcb')
    b, segs, res, lane = analyse(p)
    o, r = opens(p, inp)
    fin[arm] = dict(res=res, opens=o, segs=segs, board=b)
    print(arm, 'opens', len(o), 'lane mm', round(sum(math.hypot(s[2]-s[0], s[3]-s[1]) for s in lane)), file=sys.stderr)

# fix wires presence in final B
plan = json.load(open('data/trunks-e477/1efb10c525127ea8.json'))
fx = [s for s in plan['segments'] if s.get('type') == 'fix']
bsegs = fin['B']['segs']
def present(e, segs):
    for s in segs.get(e['net'], []):
        if LN[s[5]] != e['layer']: continue
        if (math.hypot(s[0]-e['a'][0], s[1]-e['a'][1]) < 0.02 and math.hypot(s[2]-e['b'][0], s[3]-e['b'][1]) < 0.02) or \
           (math.hypot(s[2]-e['a'][0], s[3]-e['a'][1]) < 0.02 and math.hypot(s[0]-e['b'][0], s[1]-e['b'][1]) < 0.02):
            return True
    return False
LN = fin['B']['board']['layers']
npres = sum(present(e, bsegs) for e in fx)
fixmm = sum(math.hypot(e['b'][0]-e['a'][0], e['b'][1]-e['a'][1]) for e in fx)

# pair mm at final, per pair and per layer (unit check)
bi = a.parse_board(inp)
bs = a.find_bundles(bi, str(inp), a.ratsnest(bi, max_pads=5000))
g = max([y for y in bs if {y['a'], y['b']} == {'D65', 'D79'}], key=lambda y: len(y['nets']))
pp = min(g['pitch_a'], g['pitch_b'])
pm = {}
for arm in 'AB':
    sg = fin[arm]['segs']; ns = g['nets']
    pm[arm] = [round(a._side_by_side(sg.get(ns[i]), sg.get(ns[i+1]), pitch=pp), 1) for i in range(len(ns)-1)]
    pm[arm + '_netmm'] = {n: round(sum(math.hypot(s[2]-s[0], s[3]-s[1]) for s in sg.get(n, [])), 1) for n in ns}
    pm[arm + '_netmm_bylayer'] = {n: {L: round(sum(math.hypot(s[2]-s[0], s[3]-s[1]) for s in sg.get(n, []) if s[5] == L), 1) for L in {s[5] for s in sg.get(n, [])}} for n in ns}

rows = []
cnt = dict(other_layer_no_via=0, other_layer_via_row=0, other_layer_via_norow=0, same_layer_no_via=0, same_layer_via_row=0, same_layer_via_norow=0)
for nm, r in sorted(des.items()):
    other = not (set(r['layers']) & set(r['lane_layers']))
    k = ('other' if other else 'same') + '_layer_' + ('no_via' if not r['via_near'] else ('via_row' if r['row'] else 'via_norow'))
    cnt[k] = cnt.get(k, 0) + 1
    ra, rb = fin['A']['res'].get(nm), fin['B']['res'].get(nm)
    rows.append(dict(net=nm, des_layer='/'.join(map(str, r['layers'])), des_bus_layer='/'.join(map(str, r['lane_layers'])), des_via_near=r['via_near'], des_row=r['row'],
                     A_layer='/'.join(map(str, ra['layers'])) if ra else '-', A_open=nm in fin['A']['opens'],
                     B_layer='/'.join(map(str, rb['layers'])) if rb else '-', B_open=nm in fin['B']['opens'], B_cause=fin['B']['opens'].get(nm, '')))
with open(O / 'table.tsv', 'w') as f:
    ks = list(rows[0]); f.write('\t'.join(ks) + '\n')
    for r in rows: f.write('\t'.join(str(r[k]) for k in ks) + '\n')
json.dump(rows, open(O / 'table.json', 'w'))
S = dict(n_designer_crossers=len(rows), counts=cnt, fix_wires=len(fx), fix_present_in_B=npres, fix_mm=round(fixmm, 1), pair_mm=pm,
         A_open_crossers=sum(r['A_open'] for r in rows), B_open_crossers=sum(r['B_open'] for r in rows),
         A_opens_total=len(fin['A']['opens']), B_opens_total=len(fin['B']['opens']),
         A_open_in_lane_nets=[n for n in KK if n in fin['A']['opens']], B_open_in_lane_nets=[n for n in KK if n in fin['B']['opens']],
         ours_crossers_A=len(fin['A']['res']), ours_crossers_B=len(fin['B']['res']),
         B_open_causes={c: sum(1 for r in rows if r['B_open'] and r['B_cause'] == c) for c in {r['B_cause'] for r in rows if r['B_open']}},
         des_lane_mm=round(sum(math.hypot(s[2]-s[0], s[3]-s[1]) for s in des_lane)),
         des_lane_layers={L: round(sum(math.hypot(s[2]-s[0], s[3]-s[1]) for s in des_lane if s[5] == L)) for L in {s[5] for s in des_lane}})
json.dump(S, open(O / 'summary.json', 'w'), indent=1)
print(json.dumps(S)[:1500])
