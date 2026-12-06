import json,hashlib,os
b=json.load(open('runs/e575/boards.json'))
d='runs/eval/joint-search-v9-place-v2-rs2-e14-pin40-r1/place-v2-rs2/'
h=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest() if os.path.exists(p) else None
n=0
for k,v in b.items():
    a=h(v['placed']); c=h(d+k+'/placed.kicad_pcb')
    n+= a is not None and a==c
print('v9 layouts same: %d/%d'%(n,len(b)))
