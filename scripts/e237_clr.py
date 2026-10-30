import sys
sys.path.insert(0, "router/escape")
import e197_stubs as S
c = S.Ctx("runs/builder/e237/plain_input.kicad_pcb")
ds = c.b.GetDesignSettings()
nc = ds.m_NetSettings.GetDefaultNetclass()
print("c.clr", c.clr / S.MM, "netclass", nc.GetClearance() / S.MM, "min", ds.m_MinClearance / S.MM, "edge", c.edge_clr / S.MM, "hole", c.hole_clr / S.MM, "via", c.via_d / S.MM, nc.GetViaDrill() / S.MM, "width", nc.GetTrackWidth() / S.MM)
