import sys, glob, json, os
sys.path.insert(0, ".")
import pcbnew
from router.bundle_finish.blocked import _pitch
A = "runs/autopsy/fr-keepout@v40-e11-r2/dev-v2-rs2/"
NAMES = {"PSLab": "kitspace_PSLab", "karabas-nano": "karabas-nano_karabas-nano-revB", "P8000": "P8000_WDC_Emulator"}
for s, n in NAMES.items():
    a = json.load(open([x for x in glob.glob(A + "pcbench__*.json") if n in x][0]))
    b = pcbnew.LoadBoard(a["routed"])
    ds = b.GetDesignSettings()
    w, c = _pitch(b)
    nc = {k: (v.GetTrackWidth() / 1e6, v.GetClearance() / 1e6) for k, v in ds.m_NetSettings.GetNetclasses().items()}
    print(s, "w,c", w, c, "cell", max(0.04, (w + c) / 2 * .35), "minclr", ds.m_MinClearance / 1e6, nc)
