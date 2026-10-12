"""pcb-koml helper (runs under /usr/bin/python3 with pcbnew): the clearance gridroute.py uses on a board, computed by
its own lines 53 to 62 (max of the argument, the board minimum and every netclass clearance), in mm.
usage: fb_used_clr.py <board.kicad_pcb> <arg_min_clearance_mm>; prints one JSON line."""
import json
import sys

import pcbnew

MM = 1_000_000
b = pcbnew.LoadBoard(sys.argv[1])
ds = b.GetDesignSettings()
c = int(float(sys.argv[2]) * MM)
ns = ds.m_NetSettings
cl = [ns.GetDefaultNetclass().GetClearance() or 0] + [(n.GetClearance() or 0) for n in ns.GetNetclasses().values()]
used = max([c, int(ds.m_MinClearance)] + [int(x) for x in cl])
print(json.dumps({"used_mm": used / MM, "board_min_mm": int(ds.m_MinClearance) / MM,
                  "netclass_max_mm": max(int(x) for x in cl) / MM}))
