p = 'router/bundle_core/model.py'
s = open(p).read()
s = s.replace('''class Checker(_L.Checker):''', '''class KeptLayer(list):
    """List of (a, b, net) wires plus a hash grid over their bounding boxes: near() returns only wires whose box
    comes within a margin of a query box (superset of those that can violate; callers still run the exact test)."""
    CELL = 2.0

    def __init__(self, *a):
        super().__init__(*a)
        self.grid = {}
        for i, it in enumerate(self):
            self._ins(i, it)

    def _ins(self, i, it):
        C = self.CELL
        (ax, ay), (bx, by) = it[0], it[1]
        for gx in range(int(min(ax, bx) // C), int(max(ax, bx) // C) + 1):
            for gy in range(int(min(ay, by) // C), int(max(ay, by) // C) + 1):
                self.grid.setdefault((gx, gy), []).append(i)

    def extend(self, items):
        for it in items:
            self.append(it)

    def append(self, it):
        super().append(it)
        self._ins(len(self) - 1, it)

    def near(self, x0, y0, x1, y1, m):
        C = self.CELL
        gx0, gx1 = int((min(x0, x1) - m) // C), int((max(x0, x1) + m) // C)
        gy0, gy1 = int((min(y0, y1) - m) // C), int((max(y0, y1) + m) // C)
        g = self.grid
        if gx0 == gx1 and gy0 == gy1:
            return [self[i] for i in g.get((gx0, gy0), ())]
        seen = set()
        for gx in range(gx0, gx1 + 1):
            for gy in range(gy0, gy1 + 1):
                seen.update(g.get((gx, gy), ()))
        return [self[i] for i in seen]


class KeptDict(dict):
    def setdefault(self, k, d=None):
        if k not in self:
            self[k] = KeptLayer()
        return self[k]

    def near(self, layer, x0, y0, x1, y1, m):
        kl = self.get(layer)
        return kl.near(x0, y0, x1, y1, m) if kl else ()


class Checker(_L.Checker):''', 1)
s = s.replace('''        super().__init__(d, edge_gap)
        m = d.get''', '''        super().__init__(d, edge_gap)
        self.kept = KeptDict()
        m = d.get''', 1)
s = s.replace('''        for c, e, onet in self.kept.get(layer, ()):
            need = self.w + self.c if onet != net else self.w
            if''', '''        M = self.w + self.c
        for c, e, onet in self.kept.near(layer, a[0], a[1], b[0], b[1], M):
            need = M if onet != net else self.w
            if''', 1)
open(p, 'w').write(s)
p = 'router/bundle_core/stubs.py'
s = open(p).read()
s = s.replace('''for c, e, onet in ck.kept.get(layer, ()):''', '''for c, e, onet in ck.kept.near(layer, px, py, px, py, ck.w + ck.c):''', 1)
s = s.replace('''for c, e, onet in ck.kept.get(ly, ()):''', '''for c, e, onet in ck.kept.near(ly, px, py, px, py, dia / 2 + ck.w / 2 + ck.c):''', 1)
open(p, 'w').write(s)
p = 'router/bundle_core/draw.py'
s = open(p).read()
s = s.replace("    ck.kept = {}\n", "    ck.kept = KeptDict()\n", 1)
open(p, 'w').write(s)
