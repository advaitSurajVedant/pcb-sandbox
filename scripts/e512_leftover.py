import json, glob, os
rows=[]
for c in (1,2,3):
    run=f"fr-keepout@v63-e14-c{c}"
    for a in sorted(glob.glob(f"runs/autopsy/{run}/dev-v2-rs2/*.json")):
        d=json.load(open(a)); b=os.path.basename(a)[:-5]
        if 'opens' not in d: continue
        cl=d.get('classes') or {}
        if d.get('clean') is True: continue
        base=f"runs/eval/{run}/dev-v2-rs2/{b}/s0/"
        try:
            L=open(base+"candidate.log").read().strip().splitlines()[-1]
            s=json.loads(L)
        except Exception as e:
            s={}
        rows.append(dict(board=b.replace('pcbench__',''),seed=c,opens=d['opens'],free=cl.get('free',0),
            budget=s.get('budget_s'),cap=s.get('freerouting_cap_s'),fr_exit=s.get('freerouting_exit'),
            total=s.get('total_s'),runtime=d.get('runtime_s'),fb=s.get('fallback_s'),
            rr=(s.get('reroute') or {}).get('remaining_s'),retry=str(s.get('retry'))[:60]))
json.dump(rows,open('runs/builder/e512/rows.json','w'))
print(len(rows))
for r in rows: print(r['board'][:22],r['seed'],r['opens'],r['free'],r['budget'],r['cap'],r['total'],r['runtime'],r['fb'],r['rr'])
