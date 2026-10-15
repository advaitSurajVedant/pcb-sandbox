"""placement-v10 step 1 (informational): open required connections of the 8 targets in stored routes r1..r3."""
import glob
import json
import os
import sys

sys.path.insert(0, ".")
from eval import connectivity as C  # noqa: E402

R = "runs/builder/placement-v10/step1/"
T = ["ThinkerShield", "FlashProgrammer", "kitspace_USB-C-Screen-Adapter", "VariableGainAmplifier",
     "TMC261-stepstick", "Photodiode_dethead", "shutter_Shutter_V4", "NiMH-Charger"]


def short(k):
    p = k.split("|")
    return p[1] + "." + p[2] + "@" + p[3]


out = {}
for t in T:
    ds = sorted(glob.glob(R + "r1/" + t + "*"))
    if not ds:
        print("no", t)
        continue
    bid = os.path.basename(ds[0])
    for r in ("r1", "r2", "r3"):
        d = R + r + "/" + bid + "/"
        req = C.required_of(d + "placed.kicad_pcb")
        rt = C.clusters(d + "routed.kicad_pcb")
        where = {}
        for net, gs in rt["nets"].items():
            for gi, g in enumerate(gs):
                for i in g:
                    where[rt["pads"][i]["key"]] = (net, gi)
        find = C.matcher(where)
        opens = []
        for g in req["groups"]:
            comp = {}
            for k in g:
                m = find(k)
                comp.setdefault(where[m] if m else ("missing", k), []).append(k)
            if len(comp) > 1:
                opens.append({"net": list(comp)[0][0],
                              "comps": [[short(k) for k in v][:6] for v in comp.values()]})
        out.setdefault(bid, {})[r] = opens
json.dump(out, open(R + "opens.json", "w"), indent=0)
for b, rr in out.items():
    print(b[:30], {r: len(o) for r, o in rr.items()})
