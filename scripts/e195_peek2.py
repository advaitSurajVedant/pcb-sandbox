import json
d = json.load(open('runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2/summary.json'))
r = d['rows'][0]
print(list(r)[:30])
print({k: r[k] for k in r if k.startswith('T') or k in ('board', 'runtime_s')})
print(list(r.get('detail', {}))[:20])
