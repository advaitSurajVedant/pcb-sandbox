import re
p = "router/core/ribpath.py"
s = open(p).read()
s = s.replace('''        self.laid = {"F.Cu": [], "B.Cu": []}   # (pts, half width incl. nothing else)
''', '''        self.laid = {"F.Cu": [], "B.Cu": []}   # (pts, half width incl. nothing else)
        self.routed = {"F.Cu": [], "B.Cu": []}   # E223 step 3 (default off): other nets' copper of a routed board, a costed obstacle
        self.rvias = []
        cb = os.environ.get("E223_COSTBOARD")
        if cb:
            b2 = pcbnew.LoadBoard(cb)
            for t in b2.GetTracks():
                if t.GetClass() == "PCB_VIA":
                    self.rvias.append((t.GetStart().x / MM, t.GetStart().y / MM, t.GetWidth(t.GetLayer()) / MM / 2, t.GetNetname()))
                else:
                    ly = "F.Cu" if t.GetLayer() == pcbnew.F_Cu else ("B.Cu" if t.GetLayer() == pcbnew.B_Cu else None)
                    if ly:
                        self.routed[ly].append(((t.GetStart().x / MM, t.GetStart().y / MM), (t.GetEnd().x / MM, t.GetEnd().y / MM),
                                                t.GetWidth() / MM / 2, t.GetNetname()))
''')
s = s.replace('''import heapq
import math
''', '''import heapq
import math
import os
''')
s = s.replace('''        return m


def find(''', '''        return m

    def costed(self, layer, rad, nets, clr):
        """E223 step 3: (float grid of the step surcharge where a ribbon of half-width rad would lie on another net's track,
        set of nets whose copper lies under cost). Vias of other nets are hard (returned as a bool grid)."""
        cc = float(os.environ.get("E223_CROSS", "0"))
        cost = np.zeros((self.nx, self.ny), np.float32)
        hard = np.zeros((self.nx, self.ny), bool)
        if cc <= 0:
            return cost, hard
        for a, b, hw, nm in self.routed[layer]:
            if nm in nets:
                continue
            mk = np.zeros((self.nx, self.ny), bool)
            self._seg_mark(mk, a, b, rad + hw + clr)
            cost[mk] = cc
        for x, y, r, nm in self.rvias:
            if nm in nets:
                continue
            self._seg_mark(hard, (x, y), (x, y), rad + r + clr)
        return cost, hard


def find(''')
s = s.replace('''    m = field.blocked(layer, rad, nets, clr, edge_clr)

''', '''    m = field.blocked(layer, rad, nets, clr, edge_clr)
    cost, hard = field.costed(layer, rad, nets, clr)
    m |= hard

''', 1)
s = s.replace("ng = g + STEP[nd] * (0.3 if (corr is not None and corr[ni, nj]) else 1.0) + turn", "ng = g + STEP[nd] * (0.3 if (corr is not None and corr[ni, nj]) else 1.0) + turn + float(cost[ni, nj])")
open(p, "w").write(s)
