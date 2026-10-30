import importlib.util, json, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
for PJ, DES in (("runs/builder/e209/pcbench__karabas-nano_karabas-nano-revB/plan.json", "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"),
                ("runs/builder/e209/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/plan.json", "runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb")):
    plan = json.load(open(PJ))
    d = A.parse_board(Path(DES))
    print(len(d["vias"]), d["vias"][:2], d["tracks"][:1], len(d["tracks"]))
    for bd in plan["bundles"][:8]:
        nets = set(bd["nets"])
        vs = [v for v in d["vias"] if v[4] in nets]
        print(bd["wires"], list(nets)[:2], len(vs), len([t for t in d["tracks"] if t[6] in nets]))
