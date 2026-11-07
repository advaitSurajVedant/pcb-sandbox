import json, importlib.util
spec = importlib.util.spec_from_file_location('a', 'tools/autopsy.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
plans = {'Aleste-520EX_aleste': '1efb10c525127ea8', 'karabas-nano_karabas-nano-revB': 'c82febb9497cd46e'}
out = open('runs/builder/e398/s2.tally.md', 'w')
for b, p in plans.items():
    wd = 'runs/builder/e398/s2/work/' + b
    d = a.autopsy(wd + '/routed.kicad_pcb', wd + '/input.kicad_pcb')
    tr = {s['net'] for s in json.load(open('data/trunks/%s.json' % p))['segments']}
    w = [x for x in d['list'] if x.get('class') == 'wires']
    tb = sum(1 for x in w if any(n in tr for n in x['blockers']))
    to = sum(1 for x in w if x['blockers'] and all(n in tr for n in x['blockers']))
    line = '%s opens=%d wires=%d trunk-blocked=%d trunk-only=%d' % (b, len(d['list']), len(w), tb, to)
    print(line)
    out.write(line + '\n')
