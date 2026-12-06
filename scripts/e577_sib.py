import json,glob,re,os
out=[]
for rj in glob.glob('runs/e575/out*/*/row.json')+glob.glob('runs/e573/out/*/row.json'):
    r=json.load(open(rj)); v=r.get('vias') or {}
    ours=v.get('ours') if isinstance(v,dict) else v
    if r.get('opens',0)>0 and ours==0:
        p=os.path.dirname(rj)+'/routed.kicad_pcb'
        out.append((r['id'],rj.split('/')[2],r['opens'],p))
print(len(out))
for o in out: print(o[:3])
