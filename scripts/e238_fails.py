import json,collections
d=json.load(open('runs/builder/e238/trace.json'))
s=d['sequence']
print(len(s),sum(x['laid'] for x in s))
for x in s[:60]:
    print(x['net'],x['bundle'],x['laid'],str(x['fails'])[:70],str(x['designer_block'])[:90], (x['mask'] or {}).get('masked'),(x['mask'] or {}).get('samples'))
