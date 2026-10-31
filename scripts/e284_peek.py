import sys, json, importlib.util
sp = importlib.util.spec_from_file_location("ap", "tools/autopsy.py")
ap = importlib.util.module_from_spec(sp)
sys.modules["ap"] = ap
sp.loader.exec_module(ap)
r = ap.bundles_only("runs/builder/e279/d/karabas/on/alone_in.kicad_pcb", "runs/builder/e284/full/karabas/off/routed.kicad_pcb")
print(json.dumps(r["list"][0])[:900])
