import pcbnew, sys, json
from collections import Counter
d = 'runs/builder/e258/srambo_1_srambo_1/'
for f in ('out', 'final'):
    b = pcbnew.LoadBoard(d + f + '.kicad_pcb')
    c = Counter(t.GetNetname() for t in b.GetTracks())
    print(f, c.get('', 0), len(list(b.GetTracks())), [(k, v) for k, v in c.items() if k.startswith('/AUX') or k.startswith('E258')])
    print(' pads AUX4:', [(p.GetParentFootprint().GetReference(), p.GetNumber(), p.GetNetname()) for p in b.GetPads() if 'AUX' in p.GetNetname()][:6])
p = json.load(open(d + 'plan.json'))['plan'][0]
for k in ('S', 'nets', 'Qa', 'Qb', 'LA', 'LB', 'pad_nets'):
    print(k, str(p[k])[:200])
print('stubs', str(p['stubs'][:2]))
