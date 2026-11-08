import sys, importlib.util
spec = importlib.util.spec_from_file_location("ap", "tools/autopsy.py"); ap = importlib.util.module_from_spec(spec); sys.modules["ap"] = ap; spec.loader.exec_module(ap)
R = "runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/"
r = ap.bundles_only(R + "input.kicad_pcb", "runs/builder/e465/lay.kicad_pcb", "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb")
print({k: v for k, v in r.items() if k != "list"})
for b in r["list"]:
    if b["a"] in ("J5", "J6", "RN5", "U1"):
        print({k: v for k, v in b.items() if not k.startswith("ends")})
