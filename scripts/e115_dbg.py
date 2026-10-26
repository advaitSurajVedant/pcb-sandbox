import sys, traceback, os, time
for k in ('BUNDLE_REFILL','BUNDLE_HOLES','BUNDLE_SMOOTH_VIAS','BUNDLE_VIAS','BUNDLE_NOCUT'): os.environ[k]='1'
sys.path.insert(0, ".")
import numpy as np
from router.bundle_finish import corridor_rip as c
from router.bundle_finish.finish import drc, opens
d = "runs/eval/fr-keepout@v40-e11-r2/dev-v2-rs2/pcbench__kitspace_PSLab/s0/"
import shutil
shutil.copyfile(d + "routed.kicad_pcb", "runs/builder/e115/dbg.kicad_pcb")
for ext in (".kicad_pro", ".kicad_dru"):
    if os.path.exists(d + "routed" + ext): shutil.copyfile(d + "routed" + ext, "runs/builder/e115/dbg" + ext)
import pcbnew
from router.bundle_finish.finish import _ends
m = pcbnew.LoadBoard("runs/builder/e115/dbg.kicad_pcb"); m.BuildConnectivity()
base = drc("runs/builder/e115/dbg.kicad_pcb")
for net, ia, ib in opens(base)[:3]:
    t=time.time()
    try:
        r = c.attempt("runs/builder/e115/dbg.kicad_pcb", "runs/builder/e115/dbg.n.kicad_pcb", net, ia, ib, "plain", None, print)
        print(net, r, round(time.time()-t))
    except Exception:
        traceback.print_exc(); break
