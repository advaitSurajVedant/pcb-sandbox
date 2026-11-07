import sys, pcbnew
from pathlib import Path
for R, f in ((Path("runs/builder/e406/Nunchuk/w1_t300"), "base"), (Path("runs/builder/e406/Nunchuk/w1_t300"), "lifted"),
             (Path("runs/builder/e411"), "lifted2_w1"), (Path("runs/builder/e411"), "w1_out")):
    b = pcbnew.LoadBoard(str(R / (f + ".kicad_pcb")))
    c = {}
    for t in b.GetTracks():
        if t.GetNetname() in ("+BATT", "NRF_CSN", "NRF_SCK"):
            c[t.GetNetname()] = c.get(t.GetNetname(), 0) + 1
    print(f, c)
