import pcbnew, sys
from collections import Counter
b=pcbnew.LoadBoard(sys.argv[1])
c=Counter(t.GetNetname() for t in b.GetTracks())
print([(k,v) for k,v in c.items() if 'AUX' in k or 'E258' in k], len(list(b.GetTracks())))
for x in [t for t in b.GetTracks() if 'AUX4' in t.GetNetname()][:4]:
    print(x.GetClass(),x.GetLayerName(),x.GetStart(),x.GetEnd(),pcbnew.ToMM(x.GetWidth()))
