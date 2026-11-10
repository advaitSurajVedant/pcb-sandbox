import json, math, sys
from pathlib import Path
import importlib.util
ROOT = Path("/home/advait/pcb-sandbox"); sys.path.insert(0, str(ROOT)); sys.argv = [sys.argv[0]]
sp = importlib.util.spec_from_file_location("e485l", ROOT / "router/e485_launch.py")
L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
KK = L.KK
d2 = lambda a, b, c, e: math.hypot(a - c, b - e)


def near(t, S):
    return any(s[5] == t[5] and ((d2(s[0], s[1], t[0], t[1]) < .05 and d2(s[2], s[3], t[2], t[3]) < .05) or
                                 (d2(s[0], s[1], t[2], t[3]) < .05 and d2(s[2], s[3], t[0], t[1]) < .05)) for s in S)


for arm in "BC":
    d = ROOT / "runs/builder/e485" / arm
    tr = [json.loads(l) for l in (d / "stages/trace.jsonl").read_text().splitlines()]
    ref = None
    for x in tr:
        bb = L.ap().parse_board(d / "stages" / x["file"]); nets = bb["nets"]
        segs = [t for t in bb["tracks"] if nets[t[6]] in KK]
        vias = [v for v in bb["vias"] if nets[v[4]] in KK]
        mm = sum(d2(t[0], t[1], t[2], t[3]) for t in segs)
        if x["stage"] == "legalize":
            ref = (segs, vias)
        kept = None
        if ref:
            kept = (sum(near(t, segs) for t in ref[0]), len(ref[0]),
                    sum(any(d2(v[0], v[1], w[0], w[1]) < .05 for w in vias) for v in ref[1]), len(ref[1]))
        print(arm, x["stage"], len(segs), round(mm, 1), len(vias), kept)
