import collections
import math
import os
import sys

os.environ.update(PCB_E091="1", PCB_E096="1", PCB_E119="1", PCB_E121="1", PCB_CORE_EXP_MULT="16", PCB_E131="1")
sys.path.insert(0, ".")
from router.bundle_core import stubs, vip
from router.fr_keepout import lanes as L

cnt = collections.Counter()
orig = stubs._via_ok


def dbg(ck, ix, p, net, via):
    ok = orig(ck, ix, p, net, via)
    if not ok and all(r[0] > 1e8 for r, _ in ck.pads[:1]):
        dia = via[0]
        x0, y0, x1, y1 = ck.bbox
        g = ck.gap + (dia - ck.w) / 2
        if not (x0 + g <= p[0] <= x1 - g and y0 + g <= p[1] <= y1 - g):
            cnt["bbox"] += 1
        elif any(stubs.pt_rect(p, r) < dia / 2 for r, _ in ck.keep):
            cnt["keep"] += 1
        elif any(stubs.pt_seg_lt(p[0], p[1], e[0], e[1], e[2], e[3], g) for e in ck.edges):
            cnt["edge"] += 1
        else:
            vv = [v for v, o in getattr(ck, "vias", ()) if math.dist(p, v) < dia + ck.c]
            cnt["vias" if vv else "kept"] += 1
            if not vv and cnt["kept"] < 6:
                for ly in ("F.Cu", "B.Cu"):
                    for c, e, onet in ck.kept.near(ly, p[0], p[1], p[0], p[1], dia / 2 + ck.w / 2 + ck.c):
                        print("KEPT", ly, p, net, c, e, onet, flush=True)
    return ok


stubs._via_ok = dbg
from router.bundle_core import core
core.plan("runs/builder/e129/pcbench__kitspace_120-channel-test-board/s0/input.kicad_pcb", None, 300)
print(cnt)
