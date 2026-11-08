import json
L = json.load(open('runs/autopsy/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json'))['via_plan']['bundle_report']['list']
print(len(L), len({(r['a'], r['b']) for r in L}), len({tuple(sorted(r['nets'])) for r in L}))
