import importlib.util, json
sp = importlib.util.spec_from_file_location("a", "tools/autopsy.py")
a = importlib.util.module_from_spec(sp)
sp.loader.exec_module(a)
r = a.bundles_only("runs/eval/fr-keepout@v65-e14-c3/dev-v2-rs2/pcbench__kitspace_PSLab/s0/input.kicad_pcb")
print(r["bundles"], r["wires"])
print({k: str(v)[:150] for k, v in r["list"][0].items()})
