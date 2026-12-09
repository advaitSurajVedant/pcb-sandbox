import importlib.util,sys
sp=importlib.util.spec_from_file_location("au","/home/advait/pcb-sandbox/tools/autopsy.py");au=importlib.util.module_from_spec(sp);sys.modules["au"]=au;sp.loader.exec_module(au)
from pathlib import Path
b=au.parse_board(Path("/home/advait/pcb-sandbox/runs/eval/fr-keepout@v74-e14-t1/dev-v2-rs2/pcbench__srambo_1_srambo_1/s0/routed.kicad_pcb"))
print(list(b)); print(b["layers"]); 
for k in ("tracks","vias","pads","arcs"): print(k,len(b[k]),b[k][:2])
r=au.via_plan_only("/home/advait/pcb-sandbox/runs/eval/fr-keepout@v74-e14-t1/dev-v2-rs2/pcbench__srambo_1_srambo_1/s0/routed.kicad_pcb","/home/advait/pcb-sandbox/runs/eval/fr-keepout@v74-e14-t1/dev-v2-rs2/pcbench__srambo_1_srambo_1/s0/input.kicad_pcb","/home/advait/pcb-sandbox/runs/fixtures/srambo_1_srambo_1/raw.kicad_pcb")
print(r["needless_vias"],r["designer_needless_vias"],r["planar_nets"])
