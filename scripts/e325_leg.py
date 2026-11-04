import sys, json, shutil, os
sys.path.insert(0, ".")
from router.fr_keepout import legalize
D = "runs/builder/e325/"
inp = "runs/structure-freeze/dev-v2-rs2/pcbench__Aleste-520EX_aleste/input.kicad_pcb"
shutil.copyfile(D + "imp.kicad_pcb", D + "pre_leg.kicad_pcb")
shutil.copyfile(inp, D + "input.kicad_pcb")
for ext in (".kicad_pro", ".kicad_dru"):
    p = inp.replace(".kicad_pcb", ext)
    if os.path.exists(p): shutil.copyfile(p, D + "input" + ext)
r = legalize.legalize(D + "imp.kicad_pcb", D + "input.kicad_pcb")
r.pop("spots", None); print(json.dumps(r)[:300])
