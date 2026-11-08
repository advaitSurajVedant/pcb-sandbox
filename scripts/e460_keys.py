import json, pathlib
A = json.load(open('runs/autopsy/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json'))
rep = A['via_plan']['bundle_report']['list']
print(len(rep), rep[0]['nets'][:3])
bn = {n for r in rep for n in r['nets']}
for f in pathlib.Path('data/trunks-v62').glob('*.json'):
    d = json.load(open(f)); ns = sorted({s['net'] for s in d['segments']})
    print(f.name, d.get('board'), len(d['segments']), ns[:4])
    print(' overlap with bundle nets', len(bn & set(ns)), len(bn))
