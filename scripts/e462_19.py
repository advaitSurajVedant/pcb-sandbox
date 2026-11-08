import json, glob, importlib.util
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py'); a = importlib.util.module_from_spec(sp); sp.loader.exec_module(a)
L = json.load(open('runs/autopsy/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json'))['via_plan']['bundle_report']['list']
plan = set()
for f in glob.glob('data/trunks-v62/*.json'):
    d = json.load(open(f))
    if 'Aleste' in d['board']: plan = {s['net'] for s in d['segments']}
by = a._segs_by_net(a.parse_board('runs/builder/e460/lay.kicad_pcb'))
lay = {n for n, s in by.items() if s}
new = sorted(lay - plan)
print('plan', len(plan), 'lay', len(lay), 'new', len(new), 'plan-not-in-lay', len(plan - lay))
for a_, b_ in [('D25', 'D70'), ('D62', 'D89'), ('D31', 'D89'), ('D30', 'X1')]:
    for r in L:
        if r['a'] == a_ and r['b'] == b_:
            ns = r['nets']
            print(a_, b_, len(ns), 'in plan', sum(n in plan for n in ns), 'in lay', sum(n in lay for n in ns), 'new', sum(n in new for n in ns))
            break
print(new)
