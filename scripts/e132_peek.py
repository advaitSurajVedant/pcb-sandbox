import json,glob,time,sys,os
sys.path.insert(0,'.')
A='runs/autopsy/fr-keepout@v40-e11-r2/dev-v2-rs2/'
for s,n in (("PSLab","kitspace_PSLab"),("karabas","karabas-nano_karabas"),("P8000","P8000_WDC")):
    a=json.load(open([x for x in glob.glob(A+'pcbench__*.json') if n in x][0]))
    w=[i for i in a['list'] if i['class']=='wires']
    print(s,len(a['list']),len(w),w[0] if w else None, a['routed'])
from router.bundle_finish.blocked import Model
t=time.time();m=Model(a['routed'],1.0,0.12,None);print('model s',time.time()-t,m.nx,m.ny,len(m.items))
