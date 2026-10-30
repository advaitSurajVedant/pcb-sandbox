import json
from collections import defaultdict
r = json.load(open('runs/builder/e235/laid_report.json'))['bundles']
tot = defaultdict(int)
lay = defaultdict(int)
for b in r:
    fails = {f[0] for f in b['fails']}
    for i, nm in enumerate(b['nets']):
        tot[nm] += 1
        if i not in fails and b['laid'] > 0:
            lay[nm] += 1
print('nets', len(tot), 'fully laid (upper bound)', sum(1 for n in tot if lay[n] == tot[n]),
      'wires laid', sum(b['laid'] for b in r), 'of', sum(b['wires'] for b in r))
for f in ('runs/builder/e235/drc_laid.json', 'runs/builder/e229s/H/drc_new.json'):
    print(f, len(json.load(open(f))['violations']))
