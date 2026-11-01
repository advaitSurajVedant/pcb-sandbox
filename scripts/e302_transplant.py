"""E302: transplant nets' copper from board B into board A.
Usage: e302_transplant.py A B out.kicad_pcb net1,net2,...  (prints json)"""
import sys, json
import pcbnew
A, B, OUT, nets = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(",")
a = pcbnew.LoadBoard(A); b = pcbnew.LoadBoard(B)
ta = a.GetTracks()
tb = b.GetTracks()
rm = [ta[i] for i in range(len(ta)) if ta[i].GetNetname() in nets]
add = [tb[i] for i in range(len(tb)) if tb[i].GetNetname() in nets]
for t in rm:
    a.Remove(t)
for t in add:
    c = t.Duplicate()
    c.SetNet(a.FindNet(t.GetNetname()))
    a.Add(c)
pcbnew.SaveBoard(OUT, a)
print(json.dumps({"removed": len(rm), "added": len(add)}))
