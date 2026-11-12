import json,glob,os,re
base='runs/builder'
rows=[]
for d in ('e508','e508s4'):
    for l in open(f'{base}/{d}/rows.jsonl'):
        r=json.loads(l)
        tag=r['tag'] if 'tag' in r else ''
        w=None
        for p in glob.glob(f'{base}/{d}/work/*/log.txt'):
            n=os.path.basename(os.path.dirname(p))
            b=r['board']
            if n.endswith(b) and f"-{r['arm']}-" in n and re.match(rf"s{r['seed']}-|s1-|s2-",n) and (d=='e508s4' and f"s{r['seed']}" in n.split('-')[0] or d=='e508' and n.startswith(f"s{r['seed']}-")):
                w=p
        dele=None;fr=None;tot=None
        if w:
            t=open(w).read()
            m=re.search(r'"legalize": \{"passes": \d+, "deleted": (\d+)',t)
            dele=int(m.group(1)) if m else None
            m=re.search(r'"total_s": ([\d.]+)',t); tot=float(m.group(1)) if m else None
        rows.append(dict(src=d,board=r['board'][:14],arm=r['arm'],seed=r['seed'],dele=dele,opens=r['opens'],secs=r['secs'],budget=r['budget_s'],fr1=r.get('fr1_wall_s'),w=bool(w)))
json.dump(rows,open(f'{base}/e524/rows.json','w'))
for r in sorted(rows,key=lambda r:(r['board'],r['seed'],r['arm'])): print(r['src'],r['board'],r['arm'],r['seed'],'del',r['dele'],'op',r['opens'],'t',r['secs'],'/',r['budget'],'fr1',r['fr1'])
