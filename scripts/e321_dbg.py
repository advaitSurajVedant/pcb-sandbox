"""E321 debug: pad layers/types of the D chain's net pins. Run: /usr/bin/python3 scripts/e321_dbg.py"""
import sys, collections
sys.path.insert(0, ".")
import pcbnew
b = pcbnew.LoadBoard("runs/builder/e318/L/input.kicad_pcb")
c = collections.Counter()
ex = {}
for p in b.GetPads():
    nm = p.GetNetname()
    if nm.endswith("D0") or nm.endswith("D1") or "/D" in nm and nm.split("D")[-1] in ("0", "1"):
        f = p.GetParentFootprint()
        k = (f.GetLayerName(), p.IsOnLayer(pcbnew.F_Cu), p.IsOnLayer(pcbnew.B_Cu), p.GetAttribute())
        c[k] += 1
        ex[k] = (nm, f.GetReference())
for k, v in c.items():
    print(k, v, ex[k])
print(len(list(b.GetTracks())), "tracks")
