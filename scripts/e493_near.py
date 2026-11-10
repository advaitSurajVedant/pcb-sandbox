import json, collections, pcbnew
R='runs/builder/e492/'
p=json.load(open(R+'plans/O/1efb10c525127ea8.json'))['segments']
pts=[((s['a'][0]+s['b'][0])/2,(s['a'][1]+s['b'][1])/2,s['net']) for s in p if 'KK' in s['net']]
b=pcbnew.LoadBoard(R+'O/stages/01-import.kicad_pcb')
tot=len(b.GetTracks()); hit=collections.Counter()
for t in b.GetTracks():
    if t.GetClass()!='PCB_TRACK': continue
    m=((t.GetStart().x+t.GetEnd().x)/2e6,(t.GetStart().y+t.GetEnd().y)/2e6)
    if any(abs(m[0]-x)<0.1 and abs(m[1]-y)<0.1 for x,y,_ in pts): hit[t.GetNetname()]+=1
print(tot,dict(hit))
