import re,sys,math
# usage: e389_comp.py clip.kicad_pcb netcode : components of net copper (segments/vias by shared endpoints within 1um) and closest gaps
t=open(sys.argv[1]).read(); nc=sys.argv[2]
S=[]
for m in re.finditer(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width [\d.]+\)\s*\(layer "?([\w.]+)"?\)\s*\(net (\d+)\)',t):
    if m.group(6)==nc: S.append(([float(x) for x in m.groups()[:4]],m.group(5)))
V=[]
for m in re.finditer(r'\(via[^()]*\(at ([-\d.]+) ([-\d.]+)\)[^\n]*(?:\n[^\n]*){0,6}?\(net (\d+)\)',t):
    if m.group(3)==nc: V.append((float(m.group(1)),float(m.group(2))))
P=[]
for m in re.finditer(r'\(footprint "([^"]*)"',t): pass
par=list(range(len(S)))
def f(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
def near(a,b): return math.hypot(a[0]-b[0],a[1]-b[1])<0.002
for i,(a,la) in enumerate(S):
    for j,(b,lb) in enumerate(S[:i]):
        ea=[(a[0],a[1]),(a[2],a[3])]; eb=[(b[0],b[1]),(b[2],b[3])]
        ok=any(near(p,q) for p in ea for q in eb) and (la==lb or any(near(p,v) for p in ea for v in V))
        if ok: par[f(i)]=f(j)
        elif la!=lb:
            pass
C={}
for i in range(len(S)): C.setdefault(f(i),[]).append(i)
print(len(S),'segs',len(V),'vias',len(C),'comps')
for k,v in C.items():
    xs=[S[i][0][j] for i in v for j in(0,2)]; ys=[S[i][0][j] for i in v for j in(1,3)]
    print(len(v),'segs x%.2f-%.2f y%.2f-%.2f'%(min(xs),max(xs),min(ys),max(ys)),set(S[i][1] for i in v))
print('dangling ends (comp, x, y, layer):')
for k,v in C.items():
    for i in v:
        a,l=S[i]
        for p in ((a[0],a[1]),(a[2],a[3])):
            n=sum(1 for jj,(b,lb) in enumerate(S) if jj!=i and lb==l and (near(p,(b[0],b[1])) or near(p,(b[2],b[3]))))
            if n==0: print(k%1000,p,l)
