import json
rows=[json.loads(l) for l in open('runs/builder/fr-keepout-v31/fixed/a.jsonl')]
v25=['uv']
out=[]
for r in sorted(rows,key=lambda r:(r['board'],r['route'])):
    ok = r['argv'][2:4]==['300','0'] and r['argv'][4:]==['--grid-net-width','--reroute-net-width','--mask-clearance','--grid-rules']
    out.append(dict(board=r['board'][8:],route=r['route'],open=r.get('open'),errors=r.get('errors'),clean=r.get('clean'),argv_ok=ok,mask_floor_seen=r['mask_floor_seen'],wall=r['wall'],rc=r['rc']))
json.dump(out,open('runs/builder/fr-keepout-v31/table.json','w'),indent=0)
for o in out: print(o['board'][:34],o['route'],o['open'],o['errors'],o['clean'],o['argv_ok'],o['mask_floor_seen'],o['wall'])
