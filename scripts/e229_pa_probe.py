import json, sys
from collections import Counter, defaultdict
sys.path.insert(0, "router")
import e229_swap as S
import pcbnew
cj = json.load(open("runs/builder/e229d/S1/copy.json"))
pa = cj["swap_nets"]
print(pa)
for tag, p in (("des", S.DES), ("ours", S.OURS)):
    b = pcbnew.LoadBoard(str(p))
    ly = defaultdict(Counter); nv = Counter()
    for t in b.GetTracks():
        n = t.GetNetname()
        if n in pa:
            if t.Type() == pcbnew.PCB_VIA_T: nv[n] += 1
            else: ly[n][b.GetLayerName(t.GetLayer())] += 1
    for n in pa: print(tag, n, dict(ly[n]), "vias", nv[n])
b = pcbnew.LoadBoard(str(S.INP))
for fp in b.GetFootprints():
    for pd in fp.Pads():
        if pd.GetNetname() in pa:
            print(fp.GetReference(), pd.GetNumber(), pd.GetNetname(), pd.GetAttribute(), pd.IsOnLayer(pcbnew.F_Cu), pd.IsOnLayer(pcbnew.B_Cu))
