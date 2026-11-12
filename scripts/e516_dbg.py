import sys
spec_ = sys.argv[1].split(",")  # bi:a|b
sys.argv = [sys.argv[0]]
sys.path.insert(0, "scripts")
import e516_lay as L
import numpy as np

nid = {nm: i for i, nm in enumerate(L.B["nets"])}
for sp in spec_:
    bi, end = int(sp[:-1]), sp[-1]
    b = L.bun[bi]
    n = b["wires"]
    pn = [nid.get(nm, -1) for nm in b["nets"]]
    e, o = (b["ends_a"], b["ends_b"]) if end == "a" else (b["ends_b"], b["ends_a"])
    fw, vw = (n - 1) * L.PITCH + L.W, (n - 1) * L.VPITCH + L.VIA
    mt, mv = L.build_masks(fw, vw, dict(tracks=[], vias=[]))
    r0 = L.fan_for(e, b["nets"], pn, L.B["pads"], np.mean(o, 0), [0, 1], None, None)
    r1 = L.fan_for(e, b["nets"], pn, L.B["pads"], np.mean(o, 0), [0, 1], None, mt)
    print(bi, end, "n", n, "pad-only fan:", r0 and (r0["F"], r0["S"], r0["nrm"], r0["layer"]), "| with mask:", r1 and (r1["F"], r1["S"], r1["nrm"]))
    print("   pins", e[:2], "..", e[-1])
