import pcbnew
b = pcbnew.LoadBoard("runs/builder/e223/smoke/cur.kicad_pcb")
print(type(b), hasattr(b, "GetTracks"))
print(len(list(b.GetTracks())))
t = list(b.GetTracks())[0]
b.Remove(t)
print("removed ok")
print(len(list(b.GetTracks())))
