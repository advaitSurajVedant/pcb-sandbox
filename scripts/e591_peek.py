import sys, json
sys.path.insert(0, '.')
from router import e589_launch as L
b = L.BOARDS['bobc']; S = L.V10 / b / 'place'
big = L.big_parts(S / 'input.kicad_pcb', S / 'fixed.json')
dt, dp = L.designer_targets(b, sorted(big))
for r in sorted(big):
    print(r, [round(v, 1) for v in dt[r]], dp[r][3])
fx = json.load(open(S / 'fixed.json'))
print([q.get('ref') for q in fx['fixed']])
from router.place import pcb_ops
d = pcb_ops.dump(str(S / 'input.kicad_pcb'), str(S / 'fixed.json'))
print(list(d.keys()))
for p in d['parts']:
    if p['ref'] in ('DS1', 'U1'):
        print({k: (v if k != 'var' else str(v)[:400]) for k, v in p.items() if k != 'pads'})
