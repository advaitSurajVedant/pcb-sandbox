import re
p = "router/bundle_finish/blocked.py"
s = open(p).read()
s = s.replace("def __init__(self, path, cell_scale=1.0, cell_min=0.12):",
              "def __init__(self, path, cell_scale=1.0, cell_min=0.12, window=None):")
s = s.replace("""        self.x1, self.y1 = self.x0 + bb.GetWidth() / MM, self.y0 + bb.GetHeight() / MM
""", """        self.x1, self.y1 = self.x0 + bb.GetWidth() / MM, self.y0 + bb.GetHeight() / MM
        if window:   # E069: grid only over this box (clamped to the board); outside it is a wall
            self.x0, self.y0, self.x1, self.y1 = (max(self.x0, window[0]), max(self.y0, window[1]),
                                                  min(self.x1, window[2]), min(self.y1, window[3]))
""")
s = s.replace("""        for i, it in enumerate(self.items):
            self._stamp(i, +1)
""", """        for i, it in enumerate(self.items):
            if window and not self._inside(it):
                continue
            self._stamp(i, +1)
""")
s = s.replace("    # --- bundles:", """    def _inside(self, it):
        g, m = it[2], self.w / 2 + self.c + it[4] + 0.2
        if it[0] == "pad":
            bx = (g[0], g[1], g[2], g[3])
        elif it[0] == "via":
            bx = (g[0], g[1], g[0], g[1])
        else:
            bx = (min(g[0][0], g[1][0]), min(g[0][1], g[1][1]), max(g[0][0], g[1][0]), max(g[0][1], g[1][1]))
        return not (bx[2] + m < self.x0 or bx[0] - m > self.x1 or bx[3] + m < self.y0 or bx[1] - m > self.y1)

    # --- bundles:""", 1)
open(p, "w").write(s)

p = "router/bundle_finish/finish.py"
s = open(p).read()
s = s.replace("def finish(src, dst, budget_s, log, tries=((0.25, 1), (0.25, -1), (0.5, 1), (0.5, -1))):",
              "def finish(src, dst, budget_s, log, tries=((0.25, 1), (0.25, -1), (0.5, 1), (0.5, -1)), window=False):")
s = s.replace("""            m = Model(work, SCALE, CMIN)
            A, Bq = _ends(m.b, ia, ib)""", """            m = Model(work, SCALE, CMIN, W(ia, ib))
            A, Bq = _ends(m.b, ia, ib)""")
s = s.replace("m = Model(tmp, SCALE, CMIN)", "m = Model(tmp, SCALE, CMIN, W(ia, ib))")
s = s.replace("""    for net, ia, ib in opens(base):
""", """    wb = None
    if window:   # E069: end points of every open, from the board before any move
        pb0 = pcbnew.LoadBoard(str(work))

        def W(ia, ib):
            e = _ends(pb0, ia, ib)
            if not e[0] or not e[1]:
                return None
            mg = grow[0]
            return (min(e[0][0], e[1][0]) - mg, min(e[0][1], e[1][1]) - mg, max(e[0][0], e[1][0]) + mg,
                    max(e[0][1], e[1][1]) + mg)
    else:
        def W(ia, ib):
            return None
    grow = [3.0]
    for net, ia, ib in opens(base):
""")
open(p, "w").write(s)
