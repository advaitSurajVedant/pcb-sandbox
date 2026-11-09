import importlib.util,sys,json,math,pathlib,collections
sp=importlib.util.spec_from_file_location('autopsy','tools/autopsy.py');a=importlib.util.module_from_spec(sp);sys.modules['autopsy']=a;sp.loader.exec_module(a)
b=a.parse_board(pathlib.Path('runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb'))
for k in (0,1,2):
    n='/Clocks '+chr(38)+' CRTC/KK%d'%k
    c=collections.Counter()
    for t in b['tracks']:
        if b['nets'][t[6]]==n: c[b['layers'][t[5]]]+=math.hypot(t[2]-t[0],t[3]-t[1])
    nv=sum(1 for v in b['vias'] if b['nets'][v[4]]==n)
    print('designer',n,{q:round(v) for q,v in c.items()},'vias',nv)
p=json.load(open('data/trunks-e477/1efb10c525127ea8.json'))
c=collections.Counter()
for s in p['segments']:
    if s.get('type')=='fix': c[(s['net'][-3:],s['layer'])]+=math.hypot(s['b'][0]-s['a'][0],s['b'][1]-s['a'][1])
print('plan',{k:round(v) for k,v in c.items()})
