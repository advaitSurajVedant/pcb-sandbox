import json,re,importlib.util,sys
sys.argv=['x']
src=open('scripts/e408_s3.py').read().split("s2 = open(")[0]
ns={}
exec(src,ns)
plan=json.load(open('data/trunks-e408/a022b397586ae356.json'))
ss=ns['segs']('runs/builder/e408/run/p8000/stages/01-import.kicad_pcb')
for net in ['/PC0','/PC1','VCC']:
    p=[s for s in plan['segments'] if s['net']==net]
    q=[s for s in ss if s[0]==net]
    def bb(L): 
        xs=[v for s in L for v in (s[0],s[2])]
        return (round(min(xs),1),round(max(xs),1))
    print(net,len(p),len(q),[ (s['layer'],s['a'],s['b']) for s in p[:2]],[s for s in q[:2]])
    print(' layers plan',set(s['layer'] for s in p),'import',set(s[1] for s in q), 'mm', round(sum(((s['a'][0]-s['b'][0])**2+(s['a'][1]-s['b'][1])**2)**.5 for s in p),1), round(ns['length'](q),1))
