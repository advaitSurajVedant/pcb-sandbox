import importlib.util, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
inp="runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb"
bi=A.parse_board(Path(inp)); f=A.find_bundles(bi,inp,A.ratsnest(bi,max_pads=5000))
d=A.parse_board(Path("runs/builder/e215/p_raw.kicad_pcb"))
by=A._segs_by_net(d)
print(f[0]["nets"][:3], len(d["tracks"]), list(by)[:5], [len(by.get(n,[])) for n in f[0]["nets"][:5]])
