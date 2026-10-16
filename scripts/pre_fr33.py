import json,re,os,datetime
base='runs/eval/fr-keepout@v30-e9-r1/dev-v2-rs'
rows=[json.loads(l) for l in open(base+'/results.jsonl')]
ts=lambda s: datetime.datetime.strptime(s[:23],'%Y-%m-%d %H:%M:%S.%f').timestamp()
pat=re.compile(r'^(\S+ \S+) .*pass #(\d+) .* completed in ([\d.]+) seconds .*\((\d+) unrouted')
def passes(path):
    out=[];start=None
    for l in open(path,errors='replace'):
        if 'Auto-routing stage started' in l and start is None: start=ts(l)
        m=pat.match(l)
        if m: out.append((ts(m.group(1))-(start or ts(m.group(1))),int(m.group(4))))
    return out
res=[]
for r in rows:
    d=os.path.join(base,r['board'],'s0','fr-work')
    p=passes(d+'/freerouting.log') if os.path.exists(d+'/freerouting.log') else []
    t=r['tiers']; ci=r['candidate_info']
    end=p[-1][0] if p else None
    def at(T):
        v=[u for (s,u) in p if s<=T]
        return v[-1] if v else None
    res.append(dict(board=r['board'].replace('pcbench__',''),clean=t.get('clean_pass'),nopen=(t.get('detail') or {}).get('unconnected_legal'),
        fr_end=None if end is None else round(end,1),npass=len(p),u120=at(120),u150=at(150),u180=at(180),u_end=p[-1][1] if p else None,
        rem=(ci.get('reroute') or {}).get('remaining_s'),total=ci.get('total_s')))
json.dump(res,open('runs/builder/fr-keepout-v33/pre.json','w'))
for x in sorted(res,key=lambda x:-(x['fr_end'] or 0)):
    if x['fr_end'] and x['fr_end']>20 or not x['clean']:
        print(x['board'][:26],x['clean'],x['nopen'],x['fr_end'],x['npass'],x['u120'],x['u150'],x['u180'],x['u_end'],x['rem'])
