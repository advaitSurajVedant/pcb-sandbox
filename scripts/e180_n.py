import sys, importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py"); A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
for n in ("kitspace_120-channel-test-board", "kitspace_PSLab"):
    bi = A.parse_board(str(Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb"))
    print(n, len(bi["pads"]), len(A.ratsnest(bi, max_pads=5000)), len(A.ratsnest(bi)))
