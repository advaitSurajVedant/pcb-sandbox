import os
import sys
import time
from pathlib import Path

sys.path.insert(0, "tools")
import autopsy as A  # noqa: E402

bid = sys.argv[1]
raw = Path("runs/fixtures") / bid / "raw.kicad_pcb"
unr = Path(os.path.expanduser("~/pcb-data/pcbench")) / bid / "unrouted.kicad_pcb"
t = time.time()
b = A.parse_board(raw)
print("parse", round(time.time() - t, 1), len(b["tracks"]), len(b["vias"]), len(b["pads"]), len(b["zones"]), len(b["layers"]))
t = time.time()
r = A.autopsy(raw, unr, crossings_budget=0)
print("autopsy", round(time.time() - t, 1), {k: r.get(k) for k in ("opens", "connections", "classes", "live")})
