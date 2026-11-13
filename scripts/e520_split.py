import json, importlib.util
from pathlib import Path
R = Path("runs/builder/e520/job")
bl = json.load(open("runs/builder/e519/bundles.json"))["list"]
nets = set(n for k in (17, 0, 7, 18) for n in bl[k]["nets"])
sp = importlib.util.spec_from_file_location("au", "tools/autopsy.py")
au = importlib.util.module_from_spec(sp)
sp.loader.exec_module(au)
res = {}
for arm in ("plain", "dfr"):
    for s in (0, 1, 2):
        wd = R / "work" / ("s%d-%s" % (s, arm))
        r = au.autopsy(str(wd / "routed.kicad_pcb"), str(wd / "bare.kicad_pcb"), None)
        fx = sum(1 for o in r["list"] if o["net"] in nets)
        res["%s%d" % (arm, s)] = dict(fixed=fx, other=r["opens"] - fx)
json.dump(res, open(R / "split.json", "w"))
print(json.dumps(res))
