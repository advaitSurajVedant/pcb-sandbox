import json,re,collections
d=json.load(open('runs/builder/e147/drc.json'))
rows=[]
for v in d['violations']:
    if v['severity']!='error': continue
    desc=v['description']
    m=re.search(r'\(([\d.]+) mm\); actual ([\d.]+) mm',v.get('items',[{}])[0].get('description','')) or re.search(r'min ([\d.]+) mm; actual ([\d.]+) mm',desc)
    txt=desc+' '+' '.join(i['description'] for i in v['items'])
    mm=re.search(r'(?:min|constraint:?)\s*([\d.]+)\s*mm.*?actual\s*([\d.]+)\s*mm',txt)
    req=float(mm.group(1)) if mm else None; act=float(mm.group(2)) if mm else None
    kinds=sorted(re.match(r'(\w+(?: \w+)?)',i['description']).group(1) for i in v['items'])
    rows.append(dict(type=v['type'],rule=re.search(r'\(([^)]*)\)',desc).group(1) if '(' in desc else '',kinds=kinds,req=req,actual=act,short=(round(req-act,3) if mm else None),items=[i['description'] for i in v['items']],pos=v['items'][0]['pos']))
json.dump(rows,open('runs/builder/e147/violations.json','w'),indent=1)
c=collections.Counter((r['type'],r['rule'],tuple(r['kinds'])) for r in rows)
for k,n in c.most_common(): print(n,k)
sh=[r['short'] for r in rows if r['short'] is not None]
print('short<0.05:',sum(s<0.05 for s in sh),'of',len(sh))
print(rows[0]['items'])
