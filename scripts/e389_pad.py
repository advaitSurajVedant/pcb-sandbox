import sys,math
sys.path.insert(0,'.')
from router.fr_keepout import snap_ends as S
t=open(sys.argv[1]).read(); net=sys.argv[2]; x0,y0=float(sys.argv[3]),float(sys.argv[4])
r=S._pads(t); p,v=r[0],r[1]
for k in p:
    if k.strip('"')==net.strip('"'):
        for q in p[k]:
            if abs(q[0]-x0)<1500 and abs(q[1]-y0)<1500: print('pad',q)
for q in v.get(net,[])+v.get('"%s"'%net,[]):
    if abs(q[0]-x0)<1500 and abs(q[1]-y0)<1500: print('via',q)
