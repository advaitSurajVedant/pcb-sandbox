import importlib.util, json, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("ap", "runs/builder/e144/autopsy_patched.py")
M = importlib.util.module_from_spec(spec)
sys.modules["ap"] = M
spec.loader.exec_module(M)
name = "OpenHardwareExG_Shield_OpenHardwareExG_Shield"
inp = Path.home() / "pcb-data/pcbench" / name / "unrouted.kicad_pcb"
rt = Path("runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2/pcbench__" + name + "/s0/routed.kicad_pcb")
r = M.via_plan_only(rt, inp, Path("runs/fixtures") / name / "raw.kicad_pcb")
print(json.dumps({k: r.get(k) for k in ("bundles", "bundle_connections", "bundles_net", "bundle_connections_net",
                                         "bundle_one_layer_net", "plane_layers", "signal_mm_on_planes")}))
