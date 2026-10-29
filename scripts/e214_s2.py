import json, sys, pcbnew
routed, inp, rep = sys.argv[1:4]
R = json.load(open(rep))['bundles'][10]
old = pcbnew.LoadBoard(inp)
ok = {(t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y) for t in old.GetTracks() if t.GetClass() != 'PCB_VIA'}
bd = pcbnew.LoadBoard(routed)
out = []
for t in bd.GetTracks():
    if t.GetNetname() in set(R['nets']) and (t.GetClass() == 'PCB_VIA' or (t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y) not in ok):
        if t.GetClass() == 'PCB_VIA':
            out.append(('via', t.GetNetname(), t.GetStart().x / 1e6, t.GetStart().y / 1e6, t.GetWidth() / 1e6, t.GetDrillValue() / 1e6))
        else:
            out.append(('trk', t.GetNetname(), bd.GetLayerName(t.GetLayer()), t.GetStart().x / 1e6, t.GetStart().y / 1e6, t.GetEnd().x / 1e6, t.GetEnd().y / 1e6, t.GetWidth() / 1e6))
open('runs/builder/e214/p1d/b10.json', 'w').write(json.dumps(out))
