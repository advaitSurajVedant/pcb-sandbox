import json
d = json.load(open('scoreboard/reports/2026-10-08-smoke-v1-fr-keepout-v4.json'))
r = [json.loads(l) for l in open('runs/builder/v5-smoke/results.jsonl')]
print([k for k in d['boards'][0]['tiers'] if k != 'detail'])
for a, b in zip(d['boards'], r):
    ta, tb = a['tiers'], b['tiers']
    print(a['board'][:24], ta['T2_legal_completion'], tb['T2_legal_completion'], ta['T1_shorts'], tb['T1_shorts'], tb['T0_integrity_ok'], a['runtime_s'], b['runtime_s'])
