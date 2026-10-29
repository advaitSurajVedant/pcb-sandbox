import importlib.util, json, sys, time
from pathlib import Path
sp = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(sp)
sys.modules["autopsy"] = A
sp.loader.exec_module(A)
out = {}
for b in sys.argv[1:]:
    d = Path("runs/suites/dev-v2") / b
    t = time.time()
    f = A.bundles_only(d / "input.kicad_pcb")
    t1 = time.time() - t
    r = A.bundles_only(d / "input.kicad_pcb", designer_path=Path("runs/fixtures") / b.replace("pcbench__", "") / "raw.kicad_pcb")
    keys = [k for k in r if k != "list"]
    out[b] = dict({k: r[k] for k in keys}, found=f["bundles"], found_wires=f["wires"], t_find_s=round(t1, 1))
    Path("runs/builder/e209/" + b).mkdir(parents=True, exist_ok=True)
    json.dump({"found": f["list"], "designer": r["list"]}, open("runs/builder/e209/" + b + "/bundles.json", "w"))
    print(b, json.dumps(out[b])[:400])
