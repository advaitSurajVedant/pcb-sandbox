import pcbnew, collections, re, json
b = pcbnew.LoadBoard("runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb")
L = collections.defaultdict(collections.Counter)
isd = lambda n: re.search(r"/D\d+$", n)
for t in b.GetTracks():
    if t.GetClass() == "PCB_TRACK" and isd(t.GetNetname()):
        L[t.GetNetname()][b.GetLayerName(t.GetLayer())] += 1
vias = collections.Counter(t.GetNetname() for t in b.GetTracks() if t.GetClass() == "PCB_VIA" and isd(t.GetNetname()))
c = collections.Counter()
for n, l in L.items():
    c["both" if len(l) > 1 else list(l)[0]] += 1
r = dict(nets=len(L), split=dict(c), nets_with_via=sum(1 for n in L if vias[n]), vias=sum(vias.values()),
         segs=dict(F=sum(v["F.Cu"] for v in L.values()), B=sum(v["B.Cu"] for v in L.values())))
json.dump(r, open("runs/builder/e322/designer_layers.json", "w")); print(r)
