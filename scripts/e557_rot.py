import re,math,sys
sys.argv=['x'];exec(open('scripts/e557_ses.py').read().split("res={}")[0])
sg=segs('board.ses')
t=open('runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/input.kicad_pcb').read()
out=[]
for m in re.finditer(r'\(footprint "([^"]+)"\s*\(layer "F.Cu"\)\s*\(uuid "[^"]*"\)\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',t):
    nm,x,y,a=m.group(1),float(m.group(2)),float(m.group(3)),float(m.group(4) or 0)
    if abs(a)%180!=90 or 'Resistor_Vertical_RM2.5' not in nm: continue
    # pad2 offset (2.54,0) rot a (KiCad: y down, CCW positive visually)
    th=math.radians(a); ok=(x+2.54*math.cos(th), y-2.54*math.sin(th)); fl=(x+2.54*math.cos(th), y+2.54*math.sin(th))
    d1=min(dseg(ok,p,q) for p,q in sg); d2=min(dseg(fl,p,q) for p,q in sg)
    out.append((round(d1,2),round(d2,2)));print(nm[-6:],a,x,y,round(d1,2),round(d2,2))
import collections
print(len(out),collections.Counter((d1<0.05,d2<0.05) for d1,d2 in out))
