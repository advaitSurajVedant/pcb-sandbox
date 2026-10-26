import sys, importlib.util, pcbnew
s = importlib.util.spec_from_file_location("a", "tools/autopsy.py"); A = importlib.util.module_from_spec(s); s.loader.exec_module(A)
d = "runs/builder/e138/run/A-PSLab/"
b = pcbnew.LoadBoard(d + "e136-work/plan.kicad_pcb")
print([t.GetNetname() for t in list(b.GetTracks())[:3]])
r = A.ratsnest(A.parse_board(d + "in/input.kicad_pcb"))
print(len(r), r[:2])
