"""E287 step 3 B (6 big pool boards) + C (P8000, PSLab, karabas-nano): labeller, 2 workers."""
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
NAMES = ["rfidBoard_POE", "FaradayRF-Hardware_Faraday", "PiBook_pibook", "timecircuits-hardware_BTTF-TimeCircuits",
         "Board-RZA1L_BoardRZA1", "KiCad-Library_Teensy_test_layout", "karabas-nano_karabas-nano-revB",
         "P8000_WDC_Emulator_P8000_WDC_Emulator", "kitspace_PSLab"]


def run(n):
    with open(ROOT / "runs/builder/e287" / ("bc_" + n + ".out"), "w") as f:
        try:
            subprocess.run(["uv", "run", "python", "scripts/e287_label.py", n, "--force"], stdout=f, stderr=subprocess.STDOUT,
                           cwd=ROOT, timeout=1500)
        except subprocess.TimeoutExpired:
            f.write("TIMEOUT\n")


with ThreadPoolExecutor(2) as ex:
    list(ex.map(run, NAMES))
