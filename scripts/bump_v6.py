import json
p = 'router/candidates/fr-keepout.json'
d = json.load(open(p))
d['version'] = 6
d['note'] = ('v6 (pcb-xks): DSN copper layers typed power in the .kicad_pcb (complex_hierarchy F.Cu) become signal '
             'unless a plane is assigned, so Freerouting routes on them (complex_hierarchy 0 unrouted, '
             'T2 .679 -> .777). ') + d['note']
json.dump(d, open(p, 'w'))
open('registry/pending.txt', 'a').write('fr-keepout@v6\n')
