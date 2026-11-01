import json
a=json.load(open('runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json'))
c=json.load(open('runs/builder/e315/dry/a.json'))
fx=set(c['per_net']); L=a['list']
print(a['opens'],a['classes'],list(L[0].keys()))
nets=[o.get('net') for o in L]
inf=sum(n in fx for n in nets)
from collections import Counter
cc=Counter((o['class'],o.get('net') in fx) for o in L)
print('open in fixed nets',inf,'of',len(L),dict(cc))
