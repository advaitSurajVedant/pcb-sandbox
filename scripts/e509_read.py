import json, subprocess, sys, os
W='runs/builder/e509/c1/work'
T=os.environ.get('TMPDIR','/tmp')
rows={}
for l in open('runs/builder/e509/c1/rows.jsonl'):
    r=json.loads(l); rows[(r['board'],r['arm'])]=r
out=[]
for board,spec in (('karabas-nano_karabas-nano-revB','spec-karabas.json'),('Aleste-520EX_aleste','spec-aleste.json')):
    nets=set(json.load(open('runs/builder/e509/'+spec))['nets'])
    for arm in ('plain','layer','ctrl'):
        d=f'{W}/{arm}-{board}'
        subprocess.run(['uv','run','python','tools/autopsy.py','bundles',d+'/input.kicad_pcb','--routed',d+'/routed.kicad_pcb','--json',T+'/b.json'],capture_output=True)
        subprocess.run(['uv','run','python','tools/autopsy.py','board',d+'/routed.kicad_pcb','--input',d+'/input.kicad_pcb','--json',T+'/a.json'],capture_output=True)
        b=json.load(open(T+'/b.json')); a=json.load(open(T+'/a.json'))
        best=max(b['list'],key=lambda x:len(nets&set(x['nets'])))
        mem=cr=el=0
        for o in a['list']:
            if o['net'] in nets: mem+=1
            elif nets&set(o.get('blockers',[])): cr+=1
            else: el+=1
        out.append(dict(board=board[:8],arm=arm,opens=a['opens'],cls=a['classes'],members=mem,crossers=cr,elsewhere=el,
          bundle_mm=best['ours_mm'],bundle_vias=best['ours_vias'],bundle_rows=best['ours_vias_grouped'],bundle_nets=len(nets&set(best['nets'])),
          board_mm=b['ours_mm'],board_vias=a['vias']['ours'],fr1_s=rows[(board,arm)]['fr1_wall_s']))
        print(json.dumps(out[-1]),flush=True)
json.dump(out,open('runs/builder/e509/table.json','w'))
