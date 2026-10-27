import importlib.util, json, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py"); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
for d in sorted(Path("runs/builder/e166").glob("*-?")):
    a = A.autopsy(str(d/"routed.kicad_pcb"), str(d/"input.kicad_pcb"))
    lv = a["live"]
    print(d.name, "conns", lv["connections"], "done", lv["done"], "opens", lv["connections"] - lv["done"])
