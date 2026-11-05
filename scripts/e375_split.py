"""E375: why does a no-trunk bundle get no planned trunk? Group order of lane_ribbon_lay (sorted by wires) joined to E318 lanes.json."""
import json, sys, importlib.util, collections
from pathlib import Path
R = Path('.').resolve(); sys.path.insert(0, str(R))
spec = importlib.util.spec_from_file_location('autopsy', R / 'tools/autopsy.py')
ap = importlib.util.module_from_spec(spec); sys.modules['autopsy'] = ap; spec.loader.exec_module(ap)
from router.fr_keepout.lane_ribbon_lay import groups_of
name = 'pcbench__Aleste-520EX_aleste'
inp = R / 'runs/eval/fr-keepout@v61-e14-c2/dev-v2-rs2' / name / 's0/input.kicad_pcb'
bi = ap.parse_board(inp); bl = ap.find_bundles(bi, str(inp), ap.ratsnest(bi, max_pads=5000))
gs = groups_of(bl); order = sorted(gs, key=lambda g: -sum(bl[i]['wires'] for i in g))
L = json.load(open('runs/builder/e335/work/Aleste-520EX_aleste/default/lay.json'))['groups']
print(len(bl), len(gs), len(L))
ok = sum(1 for g, r in zip(order, L) if len(g) == r['bundles'])
print('match bundles-count', ok)
b2g = {}
for gi, g in enumerate(order):
    for i in g: b2g[i] = gi
rows = [json.loads(l) for l in open('runs/builder/e373/table.jsonl') if name in l]
out = []; tot = collections.Counter()
for r in rows:
    lost = r['lost']['no-trunk']
    if lost <= 0: continue
    gi = b2g[r['bundle']]; g = L[gi]
    reason = 'laid_group_but_net_missing' if g['laid'] else 'group_not_laid:' + str(g.get('why'))
    out.append(dict(bundle=r['bundle'], mm=lost, group=gi, group_laid=g['laid'], reason=reason, group_wires=g['wires'], parts=g.get('parts'), run_mm=g.get('run_mm')))
    tot[reason] += lost
print(dict(tot))
json.dump(dict(total_by_reason=dict(tot), bundles=sorted(out, key=lambda o: -o['mm'])), open('runs/builder/e375/drop_split.json', 'w'), indent=1)
