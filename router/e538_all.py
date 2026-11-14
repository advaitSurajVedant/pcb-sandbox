"""E538: run e538_replay.py for 3 boards x t1-t3, sequentially; log to runs/builder/e538.log."""
import subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
B = ["pcbench__Aleste-520EX_aleste", "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", "pcbench__karabas-nano_karabas-nano-revB"]
with open(R / "runs/builder/e538.log", "a") as log:
    for t in ("t1", "t2", "t3"):
        for b in B:
            subprocess.run([sys.executable, str(R / "scripts/e538_replay.py"), b, t], stdout=log, stderr=subprocess.STDOUT, cwd=R)
    log.write("ALLDONE\n")
