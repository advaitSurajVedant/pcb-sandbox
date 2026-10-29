import importlib.util, json, sys
from pathlib import Path
sp = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(sp)
sys.modules["autopsy"] = A
sp.loader.exec_module(A)
rows = []
for d in sorted(Path("runs/suites/dev-v2").iterdir()):
    try:
        f = A.bundles_only(d / "input.kicad_pcb")
    except Exception as e:  # noqa
        continue
    if f["bundles"]:
        rows.append((f["wires"], f["bundles"], d.name))
rows.sort(reverse=True)
for r in rows[:14]:
    print(r)
