import sys, json, importlib.util
from pathlib import Path
sys.path.insert(0, '.')
from router import e335_lay_search as e5
spec = importlib.util.spec_from_file_location('ap', 'tools/autopsy.py'); ap = importlib.util.module_from_spec(spec); spec.loader.exec_module(ap)
out = {}
for b in ("Aleste-520EX_aleste", "karabas-nano_karabas-nano-revB"):
    src, inp = e5.board_paths(b)
    des = e5.ap()._designer(Path('.').resolve(), "pcbench__" + b)
    r = ap.bundles_only(str(inp), designer_path=str(des))
    L = r["list"]
    print(b, len(L), sorted(L[0].keys()))
    out[b] = L
json.dump(out, open('runs/builder/e509_bundles.json', 'w'), default=str)
