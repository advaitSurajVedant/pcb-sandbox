import json, re
O = 'runs/builder/e408/s3/'
N = {'P8000': 'P8000_WDC_Emulator_P8000_WDC_Emulator', 'PSLab': 'kitspace_PSLab'}
s2 = open('runs/builder/e408/s2.md').read()
out = {}
for lab, nm in N.items():
    v = []
    for c in (1, 2, 3):
        o = json.load(open('runs/autopsy/fr-keepout@v63-e14-c%d/dev-v2-rs2/pcbench__%s.json' % (c, nm)))
        v.append({(x['net'], x['class']) for x in o['list']})
    e = json.load(open(O + 'autopsy-%s.json' % lab.lower()))
    el = e['list']
    en = {x['net'] for x in el}
    anyv = {n for s in v for n, _ in s}
    allv = {n for n, _ in set.intersection(*v)}
    new = sorted(en - anyv)
    planned = set(re.findall(r'\| %s \| (\S+) \| True' % lab, s2))
    out[lab] = {'v63_opens': [len(s) for s in v], 'e408_opens': len(el), 'e408_nets': sorted(en),
                'open_in_all_v63': sorted(allv), 'new_vs_any_v63': new,
                'planned_nets_open_e408': sorted(en & planned),
                'planned_nets_open_any_v63': sorted(anyv & planned),
                'blockers_new': {x['net']: x['blockers'] for x in el if x['net'] in new},
                'blockers_all': {x['net']: x['blockers'] for x in el}}
json.dump(out, open(O + 'opens.json', 'w'), indent=1)
for k, v in out.items():
    print(k, {a: b for a, b in v.items() if not a.startswith('blockers')})
