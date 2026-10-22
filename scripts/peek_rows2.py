import json
p = 'runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2/results.jsonl'
for l in open(p):
    r = json.loads(l)
    if 'mppt' in r['board']:
        d = r['tiers']['detail']
        for k in ('required_joins', 'unconnected_legal', 'required', 'rule_set', 'counted_types', 'left_out'):
            print(k, str(d.get(k))[:400])
        print(r['tiers']['input'])
