import sys; sys.path.insert(0, ".")
import os, sys
from pathlib import Path
from router.fr_keepout import keepout
for b in ("OpenHardwareExG_Shield_OpenHardwareExG_Shield", "pwm-2420-lus_pwm-2420-lus"):
    d = Path.home() / "pcb-data/pcbench" / b
    print(b, sorted(os.listdir(d)), keepout.board_minima(d / "unrouted.kicad_pro"))
