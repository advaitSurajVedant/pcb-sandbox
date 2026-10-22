import json
p = 'runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2/results.jsonl'
rows = [json.loads(l) for l in open(p)]
r = rows[0]
print(list(r.keys()))
t = r.get('tiers') or {}
print({k: v for k, v in t.items() if k != 'detail'})
print(list(t.get('detail', {}).keys()))
for r in rows:
    if 'mppt' in r['board']:
        d = r['tiers']['detail']
        u = d.get('unconnected_legal')
        print(u if not isinstance(u, list) else u[:3])
        print(r['tiers']['T3_drc_errors'], d.get('zone_refill'))
