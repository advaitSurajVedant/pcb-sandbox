import importlib.util, sys
from pathlib import Path
sp = importlib.util.spec_from_file_location("a", "tools/autopsy.py"); a = importlib.util.module_from_spec(sp); sp.loader.exec_module(a)
bi = a.parse_board(Path(sys.argv[1]))
print(bi["pads"][:2], bi["vias"][:1], bi["layers"], bi["stats"])
