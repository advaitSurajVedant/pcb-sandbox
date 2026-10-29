import json,subprocess,sys
d=json.load(open('eval/budget_records/dev-v2-rs2-e14.json'))['boards']
s=sorted(d.items(),key=lambda x:x[1]['required'])
R='runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2/%s/s0/'
out=[]
for k,v in s[8:40]:
    r=R%k
    try:
        p=subprocess.run(['python3','tools/autopsy.py','board',r+'routed.kicad_pcb','--input',r+'input.kicad_pcb','--json','/dev/stdout'],capture_output=True,text=True,timeout=120)
        j=json.loads(p.stdout[p.stdout.index('{'):]) if '{' in p.stdout else {}
        print(k[9:40],v['required'],str(j)[:80] if not j else {x:j[x] for x in list(j)[:4] if not isinstance(j[x],(list,dict))},flush=True)
    except Exception as e: print(k,'err',e)
    if len(out)>3: pass
