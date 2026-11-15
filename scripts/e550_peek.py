import importlib.util, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
b = A.parse_board(Path("runs/fixtures/nunchuk_rf_hw_NunchukRF_V3/raw.kicad_pcb"))
print(b["pads"][:3], b["layers"], b["stats"])
