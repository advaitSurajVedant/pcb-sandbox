import sys, pcbnew
a = pcbnew.LoadBoard(sys.argv[1]); b = pcbnew.LoadBoard(sys.argv[2])
old = {t.m_Uuid.AsString() for t in a.GetTracks()}
for t in b.GetTracks():
    if t.m_Uuid.AsString() not in old:
        s, e = t.GetStart(), t.GetEnd()
        print(t.GetClass(), t.GetNetname(), t.GetLayerName(), round(s.x/1e6,3), round(s.y/1e6,3), round(e.x/1e6,3), round(e.y/1e6,3), t.GetWidth()/1e6)
for p in b.GetPads():
    c = p.GetPosition()
    if abs(c.x/1e6-float(sys.argv[3]))<4 and abs(c.y/1e6-float(sys.argv[4]))<4:
        print("pad", p.GetParentFootprint().GetReference(), p.GetNumber(), p.GetNetname(), round(c.x/1e6,3), round(c.y/1e6,3), p.GetSize().x/1e6, p.GetSize().y/1e6, p.GetShape(), p.GetLocalClearance())
