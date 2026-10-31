import sys, math
sys.path.insert(0, "/home/advait/pcb-sandbox/scripts")
import e258_build as eb

orig = eb.Chk.ok
seen = {}


def ok(self, layer, x, y, hw, clr):
    r = orig(self, layer, x, y, hw, clr)
    if not r:
        why = "track/via/edge"
        for p in self.pads:
            if (p[6] >> layer) % 2 and abs(p[0] - x) < 6 and abs(p[1] - y) < 6 and eb.rect_d(x, y, p) < hw + clr:
                why = "pad %.1fx%.1f" % (p[2], p[3])
                break
        seen[why] = seen.get(why, 0) + 1
    return r


eb.Chk.ok = ok
eb.main("pcbench__srambo_1_srambo_1")
print(seen)
