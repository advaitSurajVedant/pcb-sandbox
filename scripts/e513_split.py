import importlib.util, json, sys
from pathlib import Path
sp = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
m = importlib.util.module_from_spec(sp)
sys.modules["autopsy"] = m
sp.loader.exec_module(m)
W = Path("runs/builder/e513/work")
out = {}
for d in sorted(W.iterdir()):
    if not d.name.split("-", 2)[2].startswith(("mppt", "P8000")) or not (d / "routed.kicad_pcb").exists():
        continue
    r = m.autopsy(d / "routed.kicad_pcb", d / "input.kicad_pcb")
    out[d.name] = dict(n=r["opens"], classes=r["classes"], list=r["list"])
json.dump(out, open("runs/builder/e513/split.json", "w"), indent=1, default=str)
for k, v in out.items():
    print(k[:30], v["n"], v["classes"])
print(json.dumps(next(iter(out.values()))["list"][:1], default=str)[:600])
