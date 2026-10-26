import json
D = 'runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2/results.jsonl'
n = [json.loads(l)['board'].replace('pcbench__', '') for l in open(D) if not json.loads(l)['tiers'].get('clean_pass')]
print(len(n)); print(' '.join(n))
