import json,re,collections
d=json.load(open('runs/builder/e554/drc_exg.json'))
c=collections.Counter()
for v in (d if isinstance(d,list) else d):
    for i in v['items']:
        m=re.search(r'\[([^\]]*)\]',i)
        if m and i.startswith('Track'): c[m.group(1)]+=1
print(c.most_common(12))
