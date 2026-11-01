"""E313: after the lay run, list the nets of tracks and of the D1 pads in the saved board (pcbnew)."""
import os
import pcbnew
b = pcbnew.LoadBoard(os.environ.get("TMPDIR", "/tmp") + "/rib.kicad_pcb")
for t in b.GetTracks():
    s = t.GetStart()
    if abs(s.x / 1e6 - 145.037) < 0.01:
        print("track", t.GetNetname(), t.GetNetCode(), s.x / 1e6, s.y / 1e6)
for f in b.GetFootprints():
    if f.GetReference() == "D1":
        for p in f.Pads():
            print("D1", p.GetNumber(), p.GetNetname(), p.GetNetCode(), p.GetPosition().x / 1e6, p.GetPosition().y / 1e6)
