"""E095: put the power copper of power.kicad_pcb back onto the Freerouting import (SES import drops tracks).
    /usr/bin/python3 -m router.fr_keepout.powerfirst_merge <power.kicad_pcb> <board.kicad_pcb> <names.json>  (board edited in place)"""
import json, sys
import pcbnew

pw, fin, names = sys.argv[1:4]
pset = set(json.load(open(names)))
a = pcbnew.LoadBoard(pw)
b = pcbnew.LoadBoard(fin)
nets = {n.GetNetname(): n for n in b.GetNetInfo().NetsByName().values()}
k = 0
for t in a.GetTracks():
    if t.GetNetname() not in pset or t.GetNetname() not in nets:
        continue
    if t.Type() == pcbnew.PCB_VIA_T:
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(t.GetPosition()); v.SetWidth(t.GetWidth(pcbnew.F_Cu)); v.SetDrill(t.GetDrill())
        v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetNet(nets[t.GetNetname()]); b.Add(v)
    else:
        n = pcbnew.PCB_TRACK(b)
        n.SetStart(t.GetStart()); n.SetEnd(t.GetEnd()); n.SetWidth(t.GetWidth()); n.SetLayer(t.GetLayer())
        n.SetNet(nets[t.GetNetname()]); b.Add(n)
    k += 1
pcbnew.SaveBoard(fin, b)
print(json.dumps({"added": k}))
