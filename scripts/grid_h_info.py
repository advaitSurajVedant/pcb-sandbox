"""pcb-no12: print hole clearance, via sizes, netclass values of a stored input board. usage: grid_h_info.py <dir>"""
import sys
import collections
import pcbnew

b = pcbnew.LoadBoard(sys.argv[1] + "/input.kicad_pcb")
ds = b.GetDesignSettings()
print("hole_clr", ds.m_HoleClearance / 1e6, "h2h", ds.m_HoleToHoleMin / 1e6, "mincl", ds.m_MinClearance / 1e6,
      "viamin", ds.m_ViasMinSize / 1e6, "minthru", ds.m_MinThroughDrill / 1e6)
ns = ds.m_NetSettings
n = ns.GetDefaultNetclass()
print("default nc", n.GetClearance(), n.GetViaDiameter(), n.GetViaDrill(), n.GetTrackWidth())
c = collections.Counter((v.GetWidth() / 1e6, v.GetDrillValue() / 1e6) for v in b.GetTracks() if v.Type() == pcbnew.PCB_VIA_T)
print("vias", dict(c))
