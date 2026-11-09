import pcbnew, collections
b = pcbnew.LoadBoard("runs/builder/e475/s1/rowH8/lay.kicad_pcb")
refs = {}
for p in b.GetPads():
    refs.setdefault(p.GetNetname(), set()).add(p.GetParentFootprint().GetReference())
tr = {t.GetNetname() for t in b.GetTracks()}
c = collections.Counter(tuple(sorted(r)) for n, r in refs.items() if n in tr)
print(c)
