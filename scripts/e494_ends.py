import json, sys, math, collections, pcbnew
R='runs/builder/e492/'
plan=json.load(open(R+'plans/O/1efb10c525127ea8.json'))['segments']
b=pcbnew.LoadBoard(R+'O/fr-work/input.kicad_pcb')
nm=1e6
pads=collections.defaultdict(list)
for p in b.GetPads():
    pads[p.GetNetname()].append(p)
def onpad(net,x,y,tol=0.0):
    for p in pads.get(net,[]):
        if p.HitTest(pcbnew.VECTOR2I(int(x*nm),int(y*nm)),int(tol*nm)): return True
    return False
bynet=collections.defaultdict(list)
for s in plan: bynet[s['net']].append(s)
kk=[n for n in bynet if 'KK' in n]
print('KK nets',kk[:6],len(bynet))
def key(p): return (round(p[0],3),round(p[1],3))
for n in kk:
    segs=bynet[n]
    cnt=collections.Counter()
    for s in segs:
        cnt[key(s['a'])]+=1; cnt[key(s['b'])]+=1
    ends=[k for k,c in cnt.items() if c==1]
    onp=sum(onpad(n,k[0],k[1],0.05) for k in ends)
    # gaps: nearest other-piece endpoint for each end
    allp=[key(s[e]) for s in segs for e in 'ab']
    gaps=[]
    for s in segs:
        pass
    # chain gap: for each end with count==1 min distance to another endpoint of different piece
    mg=0
    for k in cnt:
        pass
    print(n,'pieces',len(segs),'chain ends',len(ends),'ends on own pad',onp,'pads',len(pads[n]),'maxlen',round(max(math.dist(s['a'],s['b']) for s in segs),2),'layers',collections.Counter(s['layer'] for s in segs))
