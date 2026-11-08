import pcbnew
for f in ['runs/structure-freeze/dev-v2-rs2/pcbench__Aleste-520EX_aleste/reference.kicad_pcb', 'runs/builder/e315/a_FIX/routed.kicad_pcb']:
    b = pcbnew.LoadBoard(f)
    t = list(b.GetTracks())
    print(f[-40:], len(t), set(x.GetClass() for x in t), [x.GetNetname() for x in t[:3]])
