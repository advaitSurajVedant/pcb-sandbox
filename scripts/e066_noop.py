import hashlib, sys, time
sys.path.insert(0, ".")
from router.bundle_finish.finish import finish
src = "runs/eval/bundle-core@v3-e11-r1/dev-v2-rs2/pcbench__cobwebb-junction-box_CobwebbJunctionBox/s0/routed.kicad_pcb"
h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
t = time.monotonic()
r = finish(src, "runs/builder/e066/noop.kicad_pcb", 30, lambda d: None)
print("noop", r.get("noop"), round(time.monotonic() - t, 2), "s identical", h(src) == h("runs/builder/e066/noop.kicad_pcb"))
