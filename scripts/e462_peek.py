import json, glob
d = json.load(open('runs/autopsy/fr-keepout@v64-e14-c3/dev-v2-rs2/summary.json'))
for b in d['boards']:
    r = b['via_plan'].get('bundle_report') or {}
    print(b['board'][-30:], b['clean'], len(r.get('list', [])), {k: v for k, v in r.items() if k != 'list' and not isinstance(v, (list, dict))})
print(glob.glob('data/trunks*'), glob.glob('data/*plan*'))
