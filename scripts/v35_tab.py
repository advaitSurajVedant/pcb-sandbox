import json
for l in open('runs/builder/fr-keepout-v35/fixed/on.jsonl'):
    r=json.loads(l)
    if r['argv'][-1]!='--fr-ripup-drc' or r['wall']>=300: continue
    print(r['board'][9:30],r['route'],r['open'],r['errors'],r['clean'],r['wall'],[x[:110] for x in r['ripup_lines'][-1:]])
