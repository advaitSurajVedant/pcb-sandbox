"""E116: which nets does the full bus plan lay (no ONLY_NETS)? -> runs/builder/e116/laid.json"""
import collections, json, os, sys
os.environ.update(PCB_E091="1", PCB_E096="1")
sys.path.insert(0, "/home/advait/pcb-sandbox"); os.chdir("/home/advait/pcb-sandbox")
from router.bundle_core import core
from router.bundle_core.__main__ import find_required
src = "runs/builder/e077/e092run/kitspace_120-channel-test-board/arm0/input.kicad_pcb"
core.ONLY_NETS = None
lanes, st = core.plan(src, find_required(src), 150)
c = collections.Counter((l["net"], l.get("src")) for l in lanes)
json.dump([[k[0], k[1], v] for k, v in c.items()], open("runs/builder/e116/laid.json", "w"))
open("runs/builder/e116/laid.txt", "w").write("%d lanes, %d nets, %s\n" % (len(lanes), len({l["net"] for l in lanes}), dict(collections.Counter(l.get("src") for l in lanes))))
