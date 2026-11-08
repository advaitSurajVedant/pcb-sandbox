import json,math,collections
src=open('scripts/e440_compare.py').read().replace('\nmain()\n','\n')
exec(src)
Af=json.load(open(R+'e315/a_FIX/autopsy.json'))
Asegs,Avias=parse(R+'e315/a_FIX/routed.kicad_pcb')
Tf=json.load(open(R+'e440/T_full.json'))
n=0
for o in Tf['list']:
    if o['net']!='/CPU/D4': continue
    ss=[s for s in Asegs if s[6]==o['net']];vv=[v for v in Avias if v[3]==o['net']]
    print(o['a'],o['b'],len(ss),len(vv),path(ss,vv,o['a'],o['b']) is None)
    for p in (o['a'],o['b']):
        print(p,sorted((round(min(math.hypot(s[0]-p[0],s[1]-p[1]),math.hypot(s[2]-p[0],s[3]-p[1])),2),s[5]) for s in ss)[:2])
print([ (p['a'],p['b']) for p in Af['list'] if p['net']=='/CPU/D4'])
