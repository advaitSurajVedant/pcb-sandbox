import json
for run in ('joint-search-v2-place-v2/joint-search-v2-place-v2-e7-r2.full.jsonl','placement-v4-place-v2/placement-v4-place-v2-e7-r1.record.json'):
    p='runs/referee/'+run
    if p.endswith('jsonl'):
        for l in open(p):
            if 'NavigationThing' in l:
                print(l[:1800]); break
    else:
        d=json.load(open(p)); print(list(d)); print(str(d)[:600])
