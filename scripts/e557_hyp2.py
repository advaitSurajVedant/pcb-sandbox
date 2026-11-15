import re,math,collections
D='runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/'
t=open(D+'input.kicad_pcb').read()
s=open(D+'fr-work/board.ses').read()
# ses copper by net
cop=[]  # (net,kind,(pts),w)
i=s.find('(network_out')
for m in re.finditer(r'\(net\s+("(?:[^"]|\\")*"|\S+)\s*(.*?)(?=\n\s{6,8}\(net |\Z)',s[i:],re.S):
    net=m.group(1).strip('"')
    for w in re.finditer(r'\(wire\s*\(path\s+\S+\s+(\d+)\s+([^)]*)\)',m.group(2)):
        v=list(map(float,w.group(2).split()));p=[(v[k]/1e4,-v[k+1]/1e4) for k in range(0,len(v)-1,2)]
        for a,b in zip(p,p[1:]): cop.append((net,'s',a,b,int(w.group(1))/1e4))
    for w in re.finditer(r'\(via\s+\S+\s+(-?[\d.]+)\s+(-?[\d.]+)',m.group(2)):
        a=(float(w.group(1))/1e4,-float(w.group(2))/1e4);cop.append((net,'v',a,a,1.0))
print(len(cop),collections.Counter(c[1] for c in cop))
def dseg(p,a,b):
    ax,ay=a;bx,by=b;dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy
    u=0 if L==0 else max(0,min(1,((p[0]-ax)*dx+(p[1]-ay)*dy)/L))
    return math.hypot(p[0]-ax-u*dx,p[1]-ay-u*dy)
res=collections.Counter()
for m in re.finditer(r'\(footprint "([^"]+)"\s*\(layer "F.Cu"\)\s*\(uuid "[^"]*"\)\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)',t):
    a=float(m.group(4) or 0)
    cls=int(abs(a)%180)
    end=t.find('\n\t(footprint',m.end()); body=t[m.end():end if end>0 else None]
    for p in re.finditer(r'\(pad "([^"]+)" thru_hole circle\s*\(at ([-\d.]+) ([-\d.]+)[^)]*\)\s*\(size ([\d.]+) [\d.]+\).*?\(net \d+ "([^"]*)"\)',body,re.S):
        lx,ly,sz,net=float(p.group(2)),float(p.group(3)),float(p.group(4)),p.group(5)
        th=math.radians(a); fx,fy=float(m.group(2)),float(m.group(3))
        for nm,sg in (('kicad',1),):
            px=fx+lx*math.cos(th)+sg*ly*math.sin(th); py=fy-sg*lx*math.sin(th)+ly*math.cos(th)
            # note sg only flips rotation sense
            n=0
            for c in cop:
                if c[0]==net: continue
                if dseg((px,py),c[2],c[3])<sz/2+c[4]/2-0.02: n+=1
            res[(cls,'pads')]+=1
            res[(cls,'hit')]+=(n>0)
print({str(k):v for k,v in res.items()})
