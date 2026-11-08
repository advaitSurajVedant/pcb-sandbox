"""E460 step 2: per top-gap Aleste net set, side-by-side mm (autopsy measure) in each artifact. System python3."""
from pathlib import Path
import re, json, importlib.util, pathlib
ROOT = pathlib.Path('.')
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py'); a = importlib.util.module_from_spec(sp); sp.loader.exec_module(a)
R = ROOT / 'runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0'
rep = json.load(open('runs/autopsy/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json'))['via_plan']['bundle_report']['list']
for r in rep: r['gap'] = r['designer_mm'] - r['ours_mm']
rep.sort(key=lambda r: -r['gap'])
plan = {}
for f in pathlib.Path('data/trunks-v62').glob('*.json'):
    d = json.load(open(f))
    if d.get('board', '').endswith('Aleste-520EX_aleste'):
        for s in d['segments']:
            plan.setdefault(s['net'], []).append((s['a'][0], s['a'][1], s['b'][0], s['b'][1], s['w'], s['layer']))
des = a._segs_by_net(a.parse_board(a._designer(ROOT, 'pcbench__Aleste-520EX_aleste')))
arts = {'lay': 'runs/builder/e460/lay.kicad_pcb', 'pass1': R / 'fr-work/board.kicad_pcb', 'p2r0': R / 'fr-work/p2-out-0.kicad_pcb',
        'p2r1': R / 'fr-work/p2-out-1.kicad_pcb', 'p2r2': R / 'fr-work/p2-out-2.kicad_pcb', 'final': R / 'routed.kicad_pcb'}
segs = {k: a._segs_by_net(a.parse_board(pathlib.Path(p))) for k, p in arts.items() if pathlib.Path(p).exists()}
def dsn_segs(path):
    by = {}
    for m in re.finditer(r'\(wire\s*\(path\s+(\S+)\s+([\d.]+)\s+([\d. -]+)\)\s*\(net\s+([^)]+)\)', Path(path).read_text()):
        v = [float(x) / 1000 for x in m.group(3).split()]; pts = [(v[i], -v[i + 1]) for i in range(0, len(v) - 1, 2)]
        for p, q in zip(pts, pts[1:]): by.setdefault(m.group(4).strip().strip('"'), []).append((p[0], p[1], q[0], q[1], float(m.group(2)) / 1000, m.group(1)))
    return by
segs['dsn_pass1_in'] = dsn_segs(R / 'fr-work/board.dsn')
segs['dsn_p2r0_in'] = dsn_segs(R / 'fr-work/p2-0.dsn')
def sbs(by, nets, pp, cap=None):
    return sum(a._side_by_side(by.get(nets[i]), by.get(nets[i + 1]), pitch=pp) for i in range(len(nets) - 1))

rows = []; seen = set()
for r in rep[:10]:
    ns = r['nets']; key = tuple(sorted(ns))
    if key in seen: continue
    seen.add(key); pp = min(r['pitch_a'], r['pitch_b'])
    row = dict(a=r['a'], b=r['b'], wires=r['wires'], designer=round(sbs(des, ns, pp)), plan=round(sbs(plan, ns, pp)),
               plan_nets=sum(1 for n in ns if n in plan))
    for k, by in segs.items(): row[k] = round(sbs(by, ns, pp))
    rows.append(row)
json.dump(rows, open('runs/builder/e460/split.json', 'w'), indent=1)
print(len(plan), 'plan nets;', list(arts))
for x in rows: print(json.dumps(x))
