"""E484 s1: designer KK0/KK1/KK2 copper (runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb) -> plan json for the unchanged
checker (scripts/e483_run481b.py data/trunks-e484 e484), plus per-stretch table. No job. Writes runs/builder/e484/s1_tab.json."""
import re, json, math, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
txt = (R / 'runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb').read_text()
NETS = {'307': '/Clocks & CRTC/KK0', '308': '/Clocks & CRTC/KK1', '309': '/Clocks & CRTC/KK2'}
segs, vias = [], []
for m in re.finditer(r'\(segment \(start ([\d.\-]+) ([\d.\-]+)\) \(end ([\d.\-]+) ([\d.\-]+)\) \(width ([\d.]+)\) \(layer (\S+)\) \(net (\d+)\)', txt):
    if m[7] in NETS: segs.append({'net': NETS[m[7]], 'layer': m[6], 'w': float(m[5]), 'a': [float(m[1]), float(m[2])], 'b': [float(m[3]), float(m[4])], 'type': 'fix'})
for m in re.finditer(r'\(via \(at ([\d.\-]+) ([\d.\-]+)\) \(size ([\d.]+)\) \(drill ([\d.]+)\) \(layers [^)]*\) \(net (\d+)\)', txt):
    if m[5] in NETS: vias.append({'net': NETS[m[5]], 'x': float(m[1]), 'y': float(m[2]), 'dia': float(m[3]), 'drill': float(m[4]), 'type': 'fix', 'hop': None})
key = '1efb10c525127ea8'
(R / 'data/trunks-e484').mkdir(exist_ok=True)
json.dump({'stats': {}, 'segments': segs, 'vias': vias, 'board_key': key, 'board': 'Aleste'}, open(R / 'data/trunks-e484' / (key + '.json'), 'w'))
# table
STR = [(70, 82), (98, 100), (122, 146), (147, 166), (171, 201)]
def mid(s): return ((s['a'][0] + s['b'][0]) / 2, (s['a'][1] + s['b'][1]) / 2)
tab = {'n_segs': {n[-3:]: sum(1 for s in segs if s['net'] == n) for n in NETS.values()}, 'vias': [(v['net'][-3:], v['x'], v['y'], v['dia'], v['drill']) for v in vias],
       'via_dia_set': sorted({v['dia'] for v in vias}), 'via_drill_set': sorted({v['drill'] for v in vias}), 'seg_w_set': sorted({s['w'] for s in segs}), 'stretch': {}}
def pitch(sa, sb):  # min dist between two nets' segments (same layer) inside the stretch
    best = 1e9
    for a in sa:
        for b in sb:
            if a['layer'] != b['layer']: continue
            def d(p, q, r):
                dx, dy = r[0]-q[0], r[1]-q[1]; L = dx*dx+dy*dy
                t = 0 if L == 0 else max(0, min(1, ((p[0]-q[0])*dx+(p[1]-q[1])*dy)/L))
                return math.hypot(p[0]-q[0]-t*dx, p[1]-q[1]-t*dy)
            best = min(best, min(d(a['a'], b['a'], b['b']), d(a['b'], b['a'], b['b']), d(b['a'], a['a'], a['b']), d(b['b'], a['a'], a['b'])))
    return round(best, 3) if best < 1e9 else None
for x0, x1 in STR:
    row = {}
    for n in NETS.values():
        ss = [s for s in segs if s['net'] == n and x0 <= mid(s)[0] <= x1]
        L = {}
        for s in ss: L[s['layer']] = L.get(s['layer'], 0) + math.dist(s['a'], s['b'])
        row[n[-3:]] = {k: round(v, 1) for k, v in L.items()}
    ss = {n[-3:]: [s for s in segs if s['net'] == n and x0 <= mid(s)[0] <= x1] for n in NETS.values()}
    row['pitch'] = {'01': pitch(ss['KK0'], ss['KK1']), '12': pitch(ss['KK1'], ss['KK2']), '02': pitch(ss['KK0'], ss['KK2'])}
    row['vias_in'] = [(v['net'][-3:], v['x'], v['y']) for v in vias if x0 <= v['x'] <= x1]
    tab['stretch'][f'{x0}-{x1}'] = row
json.dump(tab, open(R / 'runs/builder/e484/s1_tab.json', 'w'), indent=1)
print(len(segs), len(vias), tab['via_dia_set'], tab['via_drill_set'], tab['seg_w_set'])
