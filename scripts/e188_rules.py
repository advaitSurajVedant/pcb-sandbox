"""E188 helper (kicad python): print the grid fallback's effective clearance (mm) and each net's width (mm) as gridroute.py takes them."""
import json, sys
import pcbnew
MM = 1e6
board = pcbnew.LoadBoard(sys.argv[1])
min_c = float(sys.argv[2])
ds = board.GetDesignSettings()
ns = ds.m_NetSettings
cl = [ns.GetDefaultNetclass().GetClearance() or 0] + [(n.GetClearance() or 0) for n in ns.GetNetclasses().values()]
c = max([int(min_c * MM), int(ds.m_MinClearance)] + [int(x) for x in cl])
widths = {}
for name in board.GetNetInfo().NetsByName().keys():
    n = str(name)
    try:
        w = int(ns.GetEffectiveNetClass(n).GetTrackWidth() or 0)
    except Exception:  # noqa: BLE001
        w = 0
    widths[n] = max(w, int(0.1 * MM)) / MM
print(json.dumps({"clearance": c / MM, "widths": widths}))
