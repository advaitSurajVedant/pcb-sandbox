"""E118 debug: why the fine search yields no goal for the first sealed net."""
import math, os, sys
from pathlib import Path
os.environ.update(PCB_E091="1", PCB_E096="1", PCB_CORE_EXP_MULT="16", PCB_E114_ALLDIRECT="1", PCB_E118="1")
ROOT = Path("/home/advait/pcb-sandbox"); sys.path.insert(0, str(ROOT)); os.chdir(ROOT)
from router.bundle_core import core, exits, stubs


def hook(ck, ix, d, c, layers, max_exp=12000):
    cs = ck.w + ck.c
    a, b = c["a"], c["b"]
    P = b
    ex = (a, b)
    layer = "F.Cu"
    ck.cp = ck.c
    step = 0.1
    seen = {(0, 0)}; fr = [(0, 0)]
    pos = lambda k: (P[0] + k[0] * step, P[1] + k[1] * step)
    while fr:
        nf = []
        for k in fr:
            for dx, dy in exits.DIRS:
                nk = (k[0] + dx, k[1] + dy)
                if nk not in seen and math.dist(pos(nk), P) <= 20 and stubs._pt_ok(ck, ix, pos(nk), layer, c["net"], ex):
                    seen.add(nk); nf.append(nk)
        fr = nf
    ck.cp = 0.264
    best = {}
    for k in seen:
        if k[0] % 4 or k[1] % 4:
            continue
        n = exits.region(ck, ix, layer, c["net"], pos(k), ex, cs)
        best[round(math.dist(pos(k), P), 1)] = max(best.get(round(math.dist(pos(k), P), 1), 0), n)
    op = [d for d, n in best.items() if n >= 100]
    print("cells", len(seen), "nearest open region at", min(op) if op else None, flush=True)
    sys.exit(0)


exits.exit_route = hook
from router.bundle_core.__main__ import find_required
src = ROOT / "runs/builder/e077/e092run/kitspace_120-channel-test-board/arm0/input.kicad_pcb"
core.ONLY_NETS = {"Net-(C102-Pad1)"}
core.plan(src, find_required(src), 90)
