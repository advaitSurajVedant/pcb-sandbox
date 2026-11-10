import importlib.util, json, sys
R = "/home/advait/pcb-sandbox/"
sp = importlib.util.spec_from_file_location("autopsy", R + "tools/autopsy.py")
a = importlib.util.module_from_spec(sp); sys.modules["autopsy"] = a; sp.loader.exec_module(a)
r = a.bundles_only(R + "runs/builder/e381/karabas/input.kicad_pcb", None, R + "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb")
print(list(r.keys()))
x = r["list"][0]
print({k: (v if len(str(v)) < 150 else str(v)[:150]) for k, v in x.items()})
json.dump(r["list"], open(R + "runs/builder/e488/kb_bundles.json", "w"), default=str)
