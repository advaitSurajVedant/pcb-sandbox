import json
d=json.load(open('runs/referee/joint-search-v2-place-v2/joint-search-v2-place-v2-e7-r2.record.json'))
print(type(d).__name__, list(d)[:12] if isinstance(d,dict) else len(d))
rows=d.get('rows',d) if isinstance(d,dict) else d
if isinstance(rows,dict): rows=list(rows.values())
for r in rows:
    if 'Navigation' in json.dumps(r)[:300]:
        print(json.dumps(r)[:1500]); break
