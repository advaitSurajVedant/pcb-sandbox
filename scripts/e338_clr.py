"""Run with /usr/bin/python3: exact clearance errors of the laid copper vs other nets' pads. usage: e338_clr.py input lay -> JSON"""
import sys, json, pcbnew
inp, lay = pcbnew.LoadBoard(sys.argv[1]), pcbnew.LoadBoard(sys.argv[2])
key = lambda t: (t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetLayer())
old = {key(t) for t in inp.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T}
oldv = {(t.GetPosition().x, t.GetPosition().y) for t in inp.GetTracks() if t.Type() == pcbnew.PCB_VIA_T}
new = [t for t in lay.GetTracks() if (t.Type() == pcbnew.PCB_TRACE_T and key(t) not in old)
       or (t.Type() == pcbnew.PCB_VIA_T and (t.GetPosition().x, t.GetPosition().y) not in oldv)]
errs = 0
pads = list(lay.GetPads())
ns = lay.GetDesignSettings().m_NetSettings
for t in new:
    nc = t.GetNetCode()
    bb = t.GetBoundingBox()
    clr = ns.GetEffectiveNetClass(t.GetNetname()).GetClearance()
    for pd in pads:
        if pd.GetNetCode() in (nc, 0):
            continue
        if t.Type() == pcbnew.PCB_TRACE_T and not pd.IsOnLayer(t.GetLayer()):
            continue
        if not pd.GetBoundingBox().Inflate(clr).Intersects(bb):
            continue
        a = t.GetEffectiveShape(t.GetLayer())
        b = pd.GetEffectiveShape(t.GetLayer())
        d = a.GetClosestDistance(b)
        if d < clr - 1000:
            errs += 1
print(json.dumps(dict(new=len(new), errs=errs)))
