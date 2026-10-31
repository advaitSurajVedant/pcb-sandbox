import sys, pcbnew
b = pcbnew.LoadBoard("runs/builder/e270/pcbench__karabas-nano_karabas-nano-revB/s0/alone_in.kicad_pcb")
fp = {f.GetReference(): f for f in b.GetFootprints()}
rn = {}
for r in ("RN4", "RN5"):
    for p in fp[r].Pads():
        if p.GetNetname(): rn[p.GetNetname()] = r
out = []
for p in sorted(fp["J5"].Pads(), key=lambda p: (pcbnew.ToMM(p.GetPosition().y), pcbnew.ToMM(p.GetPosition().x))):
    out.append((p.GetNumber(), rn.get(p.GetNetname(), "-")))
print(out)
