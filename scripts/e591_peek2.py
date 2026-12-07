import sys, json
sys.path.insert(0, '.')
from router import e589_launch as L
from router.place import pcb_ops
b = L.BOARDS['bobc']; S = L.V10 / b / 'place'
d = pcb_ops.dump(str(S / 'input.kicad_pcb'), str(S / 'fixed.json'))
print('area', d['area'], 'clr', d['clr'], 'edge', d['edge_clr'])
print('keepouts', str(d['keepouts'])[:200])
for p in d['parts']:
    if not p['free']:
        print('fixed', p['ref'], round(p['x'], 1), round(p['y'], 1), p['side'], p.get('box'))
for p in d['parts']:
    if p['ref'] in ('DS1', 'U1'):
        print(p['ref'], p['var'][0]['box'], len(p['var']), [v.get('rot') for v in p['var']])
