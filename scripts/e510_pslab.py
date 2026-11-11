import sys, json, importlib.util
from pathlib import Path
sys.path.insert(0, '.')
from router import e335_lay_search as e5
spec = importlib.util.spec_from_file_location('ap', 'tools/autopsy.py'); ap = importlib.util.module_from_spec(spec); spec.loader.exec_module(ap)
b = "kitspace_PSLab"
src, inp = e5.board_paths(b)
des = e5.ap()._designer(Path('.').resolve(), "pcbench__" + b)
r = ap.bundles_only(str(inp), designer_path=str(des))
L = sorted(r["list"], key=lambda x: -(x["designer_mm"] or 0))
for x in L[:3]:
    print(x["wires"], round(x["designer_mm"] or 0), x["a"], x["b"], str(x["nets"])[:100])
json.dump(dict(nets=list(L[0]["nets"]), layer="F.Cu", a=L[0]["a"], b=L[0]["b"]), open('runs/builder/e510/spec-pslab.json', 'w'))
