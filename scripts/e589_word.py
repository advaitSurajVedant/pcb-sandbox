import json,statistics as st,collections
r=[json.loads(l) for l in open('runs/e589/rows.jsonl')]
g=collections.defaultdict(list); bad=[]
for x in r:
    if x['opens'] is None or x['route_s']<30: bad.append((x['board'],x['arm'],x['setting'],x['route_s'])); continue
    g[(x['board'],x['arm'])].append(x)
for k,v in sorted(g.items()):
    o=[x['opens'] for x in v]
    print(k,o,'med',st.median(o),'min',min(o),'spread',max(o)-min(o),'sh',sum(x['shorts'] for x in v),'P0',all(x['P0'] for x in v),'t',[x['route_s'] for x in v])
    c=collections.Counter()
    for x in v: c.update(x['causes'])
    print('   causes sum',dict(c))
print('void',bad)
