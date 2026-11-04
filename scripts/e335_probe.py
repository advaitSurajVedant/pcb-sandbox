import importlib.util, sys, json, time
from pathlib import Path
R = Path('.').resolve()
spec = importlib.util.spec_from_file_location("autopsy", R / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = ap; spec.loader.exec_module(ap)
n = sys.argv[1]
t = time.time()
inp = R / ("runs/builder/e332/%s/input.kicad_pcb" % n)
des = ap._designer(R, "pcbench__" + n) or ap._designer(R, n)
print(des)
r = ap.bundles_only(str(inp), str(R / ("runs/builder/e332/%s/kept_all.kicad_pcb" % n)), str(des))
print({k: v for k, v in r.items() if k != "list"}, time.time() - t)
print(json.dumps(r["list"][0])[:700])
