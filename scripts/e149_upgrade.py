"""E149: re-save the boards' unrouted input and the designer's raw copper in the current format via pcbnew (run with
/usr/bin/python3): runs/builder/e149/up/<board>/{unrouted,raw}.kicad_pcb. usage: e149_upgrade.py <board name>..."""
import os, sys
from pathlib import Path
import pcbnew
for n in sys.argv[1:]:
    d = Path("runs/builder/e149/up") / n
    d.mkdir(parents=True, exist_ok=True)
    for src, dst in ((Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb", "unrouted.kicad_pcb"),
                     (Path("runs/fixtures") / n / "raw.kicad_pcb", "raw.kicad_pcb")):
        pcbnew.SaveBoard(str(d / dst), pcbnew.LoadBoard(str(src)))
    print(n, "saved", flush=True)
os._exit(0)
