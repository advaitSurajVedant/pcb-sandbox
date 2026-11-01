"""E295 s3: how many of srambo's 63 lanes pass apply()'s length test, per flag combo (token/pin tests assumed ok)."""
import json, math
from router.fr_keepout import lane_ribbon as LR

lanes = json.load(open("runs/builder/e291/full/srambo/all/fr-work/lanes.json"))
for cap, tight in ((0, 0), (1, 0), (1, 1), (0, 1)):
    rank, n = {}, 0
    for ln in lanes:
        g = ln.get("group")
        rank[g] = rank.get(g, 0) + 1
        a = rank[g] * LR.STEP
        d0 = ln["w"] + ln["clr"] + LR.GAPX
        gap = d0 if tight else max(LR.CLR0, d0)
        L = sum(math.hypot(b[0] - p[0], b[1] - p[1]) for p, b in zip(ln["pts"], ln["pts"][1:]))
        if cap:
            amax = (L - 3 * d0) / 2 - gap - 0.01
            a = max(min(a, amax), 2 * d0 if amax >= 2 * d0 else max(amax, 0.0))
        c = a + gap
        n += L > 2 * c + 3 * d0
    print("cap=%d tight=%d lanes=%d/%d" % (cap, tight, n, len(lanes)))
