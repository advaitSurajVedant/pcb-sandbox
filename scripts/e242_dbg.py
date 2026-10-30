import sys, shutil
sys.path.insert(0, ".")
from pathlib import Path
from router.learn.viaspot import finisher as F
from eval import sexpr, geom, metrics
orig = "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__kitspace_120-channel-test-board/s0/routed.kicad_pcb"
shutil.copyfile("runs/builder/e242/s4-120-M/cand.kicad_pcb", "runs/builder/e242/c.kicad_pcb")
print(F.prune_dangling(Path("runs/builder/e242/c.kicad_pcb"), orig))
old = {F._key(c) for c in geom.copper(sexpr.parse_file(orig))}
t = sexpr.parse_file("runs/builder/e242/c.kicad_pcb")
v = [c for c in geom.copper(t) if sexpr.head(c) == "via" and abs(geom.xy(c, "at")[0] - 108.727) < .01]
print([F._key(c) in old for c in v], F._key(v[0]) if v else None)
