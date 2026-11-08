import json, importlib.util, pathlib
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py'); a = importlib.util.module_from_spec(sp); sp.loader.exec_module(a)
rep = json.load(open('runs/autopsy/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json'))['via_plan']['bundle_report']['list']
plan = {}
for f in pathlib.Path('data/trunks-v62').glob('*.json'):
    d = json.load(open(f))
    if d.get('board', '').endswith('Aleste-520EX_aleste'):
        for s in d['segments']: plan[s['net']] = plan.get(s['net'], 0) + 1
lay = a._segs_by_net(a.parse_board(pathlib.Path('runs/builder/e460/lay.kicad_pcb')))
R = pathlib.Path('runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0')
p1 = a._segs_by_net(a.parse_board(R / 'fr-work/board.kicad_pcb'))
inp = a._segs_by_net(a.parse_board(R / 'input.kicad_pcb'))
print('plan nets', len(plan), 'sample', list(plan)[:3])
for r in rep[:3]:
    for n in r['nets'][:4]:
        print(r['a'], r['b'], n, 'plan', plan.get(n), 'lay', len(lay.get(n, [])), 'board.pcb', len(p1.get(n, [])), 'input', len(inp.get(n, [])))
print('lay nets', len(lay), 'in plan', len(set(lay) & set(plan)), 'lay-not-plan', len(set(lay) - set(plan)))
