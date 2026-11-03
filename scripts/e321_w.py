"""E321: track widths in the designer's Aleste copper vs the net class and board minimum. /usr/bin/python3 scripts/e321_w.py"""
import sys, collections
sys.path.insert(0, ".")
import pcbnew
b = pcbnew.LoadBoard("runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb")
c = collections.Counter(round(pcbnew.ToMM(t.GetWidth()), 3) for t in b.GetTracks() if t.GetClass() == "PCB_TRACK")
print(c.most_common(6))
ds = b.GetDesignSettings()
print("min track", pcbnew.ToMM(ds.m_TrackMinWidth), "min clr", pcbnew.ToMM(ds.m_MinClearance))
nc = ds.m_NetSettings.GetDefaultNetclass()
print("default nc", pcbnew.ToMM(nc.GetTrackWidth()), pcbnew.ToMM(nc.GetClearance()))
