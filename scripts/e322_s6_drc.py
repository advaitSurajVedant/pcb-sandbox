import json,subprocess,sys,collections
sys.path.insert(0,'.')
import pcbnew
k=json.load(open('runs/builder/e322_s3/kept.json'))['segments']
def key(n,l,a,b):
    a=(round(a[0],2),round(a[1],2));b=(round(b[0],2),round(b[1],2));return (n,l,)+tuple(sorted([a,b]))
want=collections.Counter(key(s['net'],s['layer'],s['a'],s['b']) for s in k)
for arm in 'TC':
    b=pcbnew.LoadBoard(f'runs/builder/e322/{arm}/routed.kicad_pcb')
    have=collections.Counter()
    for t in b.GetTracks():
        if t.GetClass()=='PCB_TRACK':
            have[key(t.GetNetname(),t.GetLayerName(),(t.GetStart().x/1e6,t.GetStart().y/1e6),(t.GetEnd().x/1e6,t.GetEnd().y/1e6))]+=1
    print(arm,'trunk segs present exactly',sum(1 for x in want if have[x]),'of',len(want),flush=True)
