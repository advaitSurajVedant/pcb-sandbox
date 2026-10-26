import json
D = 'runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2/results.jsonl'
rows = [json.loads(l) for l in open(D)]
print(rows[0]['tiers'], rows[0]['candidate_info'])
