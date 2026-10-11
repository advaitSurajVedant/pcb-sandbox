"""KiCad python helper: print {item uuid: owning footprint uuid, or null for a board item} of a board."""
import json
import sys
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
m = {}
for f in b.GetFootprints():
    r = f.m_Uuid.AsString()
    m[r] = r
    for p in f.Pads():
        m[p.m_Uuid.AsString()] = r
    for g in f.GraphicalItems():
        m[g.m_Uuid.AsString()] = r
    for fl in f.GetFields():
        m[fl.m_Uuid.AsString()] = r
for d in list(b.GetDrawings()) + list(b.GetTracks()) + list(b.Zones()):
    m.setdefault(d.m_Uuid.AsString(), None)
print(json.dumps(m))
