import json,collections
r=json.load(open('runs/builder/e209/fast/rep.json'))
for i,b in enumerate(r['bundles']):
    if b['laid']<b['wires']:
        f=b.get('fails',[])
        print(i,b['wires'],b['laid'],b.get('astar','-'),b.get('why','')[:20],collections.Counter((x['at'] if isinstance(x['at'],int) else 'v',x['hit'].split('/')[0]) for x in f).most_common(3))
