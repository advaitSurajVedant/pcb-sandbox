p = "/home/advait/pcb-sandbox/scripts/e258_build.py"
t = open(p).read()
t = t.replace('''def side(pins, toward):''', '''def rect_d(x, y, p):
    """distance from point to the oriented rectangle pad p (0 inside)."""
    a = math.radians(p[4])
    dx, dy = x - p[0], y - p[1]
    lx, ly = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
    qx, qy = max(abs(lx) - p[2] / 2, 0), max(abs(ly) - p[3] / 2, 0)
    return math.hypot(qx, qy)


class Chk:
    def __init__(self, bi, ownnets, nl):
        self.idx = sn.Index(bi["tracks"], bi["vias"], [], bi["nets"], nl, bi["edges"])
        self.pads = [p for p in bi["pads"] if p[7] not in ownnets]

    def ok(self, layer, x, y, hw, clr):
        if not self.idx.ok(layer, x, y, hw, clr, "__x__"):
            return False
        for p in self.pads:
            if p[6] >> layer & 1 and abs(p[0] - x) < 6 and abs(p[1] - y) < 6 and rect_d(x, y, p) < hw + clr:
                return False
        return True

    def seg_ok(self, layer, a, b, hw, clr):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.1))
        return all(self.ok(layer, a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, hw, clr) for i in range(n + 1))


def side(pins, toward):''')
t = t.replace('idx = sn.Index(bi["tracks"], bi["vias"], [p for p in bi["pads"] if p[7] not in ownnets], bi["nets"], nl, bi["edges"])', 'idx = Chk(bi, ownnets, nl)')
t = t.replace('idx.seg_ok(L if L < nl else 0, pin, Q, w / 2, clr, "__x__")', 'idx.seg_ok(L if L < nl else 0, pin, Q, w / 2, clr)')
t = t.replace('idx.ok(L, P[0], P[1], W / 2, clr, "__x__")', 'idx.ok(L, P[0], P[1], W / 2, clr)')
open(p, "w").write(t)
