import json, glob, os
F='runs/builder/fastloop/v40-e14/'
R='runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/'
R1='runs/autopsy/fr-keepout@v40-e14-c1/dev-v2-rs2/'
def cause(a):
    c={}
    for x in a.get('list',[]):
        k=x.get('cause') if isinstance(x,dict) else None
        c[k]=c.get(k,0)+1
    return c
for b in sorted(os.listdir(F)):
    d=F+b
    if not os.path.exists(d+'/autopsy.json'): continue
    a=json.load(open(d+'/autopsy.json'))
    tr=[json.loads(l) for l in open(d+'/stages/trace.jsonl')] if os.path.exists(d+'/stages/trace.jsonl') else []
    prev=0; slow=[]
    for t in tr:
        dt=t['t_s']-prev; prev=t['t_s']
        if dt>60: slow.append((t['stage'],round(dt)))
    refs=[]
    for rr in (R,R1):
        p=rr+'pcbench__'+b+'.json'
        if os.path.exists(p):
            ra=json.load(open(p)); refs.append((ra.get('opens'),cause(ra),ra.get('vias')))
    print(b[:22],'here',a.get('opens'),cause(a),a.get('vias'),'ref',refs,'slow',slow)
