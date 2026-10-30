import subprocess,json,collections,os,glob
t=os.environ.get('TMPDIR','/tmp')
for b in 'kp':
    o=t+'/in_'+b+'.json'
    subprocess.run(['tools/kicad-cli','pcb','drc','--severity-error','--format','json','-o',o,'runs/builder/e216/%s_ALL_0/plain_input.kicad_pcb'%b],capture_output=True)
    d=json.load(open(o)); print(b,dict(collections.Counter(v['type'] for v in d['violations'])))
# v40 route time on karabas, from e14 eval logs
for f in glob.glob('runs/eval/*/*/*karabas*/s*/log.json')[:6]:
    try:
        j=json.load(open(f)); print(f, {k:j[k] for k in j if 'route' in k or k in('seconds','budget_s')})
    except Exception as e: print(f,e)
