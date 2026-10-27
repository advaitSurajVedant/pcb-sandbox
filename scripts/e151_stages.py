import subprocess,sys,json,collections,os
board=sys.argv[1]; out=sys.argv[2]
os.makedirs(out,exist_ok=True)
d=board+'/stages'
res={}
for f in sorted(os.listdir(d)):
    if not f.endswith('.kicad_pcb'): continue
    o=f'{out}/{f[:-10]}.json'
    subprocess.run(['tools/kicad-cli','pcb','drc','--format','json','--severity-error','-o',o,f'{d}/{f}'],capture_output=True)
    try: v=json.load(open(o))['violations']
    except Exception as e: res[f]=str(e); continue
    res[f]=dict(collections.Counter(x['type'] for x in v))
for k,v in res.items(): print(k,v)
