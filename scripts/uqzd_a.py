import json,glob
for f in sorted(glob.glob('scoreboard/reports/*joint-search-v2-place-v2-e7-run*.json'))+sorted(glob.glob('scoreboard/reports/*placement-v4-place-v2-e7-run1.json')):
    d=json.load(open(f))
    print(f.split('/')[-1], [k for k in d if k not in('first_line',)][20:45])
    for k,v in d.items():
        if isinstance(v,(list,dict)) and len(str(v))>300: print('  big',k,type(v).__name__,len(v))
