import json,re,sys,math,collections
S='runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/fr-work/'
rows=json.load(open('runs/builder/e556/rows.json'))
def load(f):
    t=open(S+f).read(); pts=[];vias=[]
    for m in re.finditer(r'\(wire\s*\(path\s+\S+\s+(\d+)\s+([^)]*)\)',t):
        v=list(map(float,m.group(2).split()));w=int(m.group(1))
        pts+=[(v[i]/10000,-v[i+1]/10000,w) for i in range(0,len(v)-1,2)]
    for m in re.finditer(r'\(via\s+\S+\s+(-?[\d.]+)\s+(-?[\d.]+)',t):
        vias.append((float(m.group(1))/10000,-float(m.group(2))/10000))
    return pts,vias
def segs(f):
    t=open(S+f).read();out=[]
    for m in re.finditer(r'\(wire\s*\(path\s+\S+\s+(\d+)\s+([^)]*)\)',t):
        v=list(map(float,m.group(2).split()));p=[(v[i]/10000,-v[i+1]/10000) for i in range(0,len(v)-1,2)]
        out+=list(zip(p,p[1:]))
    return out
def dseg(p,a,b):
    ax,ay=a;bx,by=b;dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,((p[0]-ax)*dx+(p[1]-ay)*dy)/L))
    return math.hypot(p[0]-ax-t*dx,p[1]-ay-t*dy)
res={}
for f in ['board.ses','board-starved.ses']:
    sg=segs(f);_,vi=load(f);c=collections.Counter()
    for r in rows:
        xy=(r[-1]['x'],r[-1]['y'])
        hit=min([dseg(xy,a,b) for a,b in sg]+[math.hypot(xy[0]-v[0],xy[1]-v[1]) for v in vi])
        c['near<0.6' if hit<0.6 else 'far']+=1
    res[f]=dict(c,nseg=len(sg),nvia=len(vi))
print(json.dumps(res))
_,vi=load('board.ses')
print([v for v in vi if math.hypot(v[0]-195.58,v[1]-76.2)<1.0])
sg=segs('board.ses');print(min(dseg((195.58,76.2),a,b) for a,b in sg))
print('---')
for y in (66.04,68.58,71.12,73.66,76.2,78.74):
    print(y,round(min(dseg((195.58,y),a,b) for a,b in sg),3))
print('R106')
for y in (83.82,86.36,88.9):
    print(y,round(min(dseg((137.16,y),a,b) for a,b in sg),3))
print('TYPES')
vs=load('board.ses')[1]
c=collections.Counter()
for r in rows:
    xy=(r[-1]['x'],r[-1]['y'])
    d=min([dseg(xy,a,b) for a,b in sg]+[math.hypot(xy[0]-v[0],xy[1]-v[1]) for v in vs])
    c[(r[0],'ses' if d<0.9 else 'notses')]+=1
print(dict(c))
