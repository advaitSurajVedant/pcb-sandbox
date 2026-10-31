import importlib.util, sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = ap; spec.loader.exec_module(ap)
src = sys.argv[1]
bi = ap.parse_board(Path(src))
b = ap.find_bundles(bi, src, ap.ratsnest(bi, max_pads=5000))
print(len(b))
d = b[0]
print({k: (v if not isinstance(v, list) else v[:2]) for k, v in d.items()})
