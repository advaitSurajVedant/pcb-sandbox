"""E250: list new vias with copper on one layer only (dangling) in the litseq board; remove them if --fix"""
import sys
import pcbnew

f = "runs/builder/e250/DE/litseq.kicad_pcb"
b = pcbnew.LoadBoard(f)
inp = pcbnew.LoadBoard("runs/builder/e250/DE/plain_input.kicad_pcb")
old = set()
for v in inp.GetTracks():
    if v.GetClass() == "PCB_VIA":
        old.add((v.GetPosition().x, v.GetPosition().y))
tr = [t for t in b.GetTracks() if t.GetClass() != "PCB_VIA"]
bad = []
for v in b.GetTracks():
    if v.GetClass() != "PCB_VIA" or (v.GetPosition().x, v.GetPosition().y) in old:
        continue
    ly = set()
    for t in tr:
        if t.GetNetCode() == v.GetNetCode() and t.HitTest(v.GetPosition(), 1000):
            ly.add(t.GetLayer())
    if len(ly) < 2:
        bad.append(v)
print("dangling new vias", [(round(v.GetPosition().x / 1e6, 2), round(v.GetPosition().y / 1e6, 2), v.GetNetname()) for v in bad])
if "--fix" in sys.argv:
    for v in bad:
        b.Remove(v)
    pcbnew.SaveBoard(f.replace("litseq", "litseq_fixed"), b)
