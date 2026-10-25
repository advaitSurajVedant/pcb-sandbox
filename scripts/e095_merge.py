"""E095: put the power copper (power.kicad_pcb) back onto the Freerouting import (final.kicad_pcb): the SES import drops tracks.
    /usr/bin/python3 scripts/e095_merge.py <power.kicad_pcb> <final.kicad_pcb> <out.kicad_pcb>"""
import json, sys
import pcbnew
pw, fin, out = sys.argv[1:4]
pset = set(json.load(open("runs/builder/e094/pw.json")))
a = pcbnew.LoadBoard(pw)
b = pcbnew.LoadBoard(fin)
nets = {n.GetNetname(): n for n in b.GetNetInfo().NetsByName().values()}
k = 0
for t in a.GetTracks():
    if t.GetNetname() not in pset:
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
pcbnew.SaveBoard(out, b)
print(json.dumps({"added": k}))
