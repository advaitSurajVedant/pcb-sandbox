import sys
import pcbnew
for f in sys.argv[1:]:
    b = pcbnew.LoadBoard(f)
    d = b.GetDesignSettings()
    nc = d.m_NetSettings.GetDefaultNetclass()
    print(f.split("/")[-2][:20], nc.GetClearance() / 1e6, d.m_MinClearance / 1e6, d.m_HoleClearance / 1e6,
          d.m_HoleToHoleMin / 1e6)
