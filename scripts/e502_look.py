import json, collections
R='runs/builder/e492/plans/'
for a in 'PO':
    d=json.load(open(R+a+'/1efb10c525127ea8.json'))
    print(a, list(d.keys()), len(d['segments']))
    c=collections.Counter((s['net'],s['layer'],s.get('type')) for s in d['segments'])
    for k,v in sorted(c.items()): print(' ',k,v)
    for k in d:
        if k not in('segments','stats'): print(k, str(d[k])[:300])
