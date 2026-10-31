import sys, pcbnew
d = "/home/advait/pcb-sandbox/runs/builder/e258/" + sys.argv[1] + "/fr-work/"
b = pcbnew.LoadBoard(d + "board.kicad_pcb")
print("fps", len(b.GetFootprints()), [f.GetReference() for f in b.GetFootprints() if f.GetReference().startswith("E2")])
print("import", pcbnew.ImportSpecctraSES(b, d + "board.ses"))
print("tracks", len(b.GetTracks()))
