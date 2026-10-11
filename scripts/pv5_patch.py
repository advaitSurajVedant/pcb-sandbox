import re
from pathlib import Path
p = Path("router/place/pcb_ops.py"); s = p.read_text()
s = s.replace('''def pads(fp):
    return [[p.GetNetname()''', '''def cupads(fp):
    """Copper extent of every pad (bounding box, NOT grown), mm; pads with no copper layer and no hole are skipped."""
    out = []
    for p in fp.Pads():
        try:
            cu = p.IsOnCopperLayer() or p.GetDrillSize().x > 0
        except Exception:
            cu = True
        if cu:
            q = p.GetBoundingBox()
            out.append([q.GetX() / MM, q.GetY() / MM, q.GetRight() / MM, q.GetBottom() / MM])
    return out

def pads(fp):
    return [[p.GetNetname()''')
s = s.replace('''                d["var"].append({"box": bx, "src": src, "pads": pd, "th": th})''',
'''                cu = [[t[0] - d["x"], t[1] - d["y"], t[2] - d["x"], t[3] - d["y"]] for t in cupads(fp)]
                d["var"].append({"box": bx, "src": src, "pads": pd, "th": th, "cu": cu})''')
s = s.replace('''"parts": parts, "clr": CLR}''', '''"parts": parts, "clr": CLR,
                      "edge_clr": _d.m_CopperEdgeClearance / MM}''')
p.write_text(s)

p = Path("router/place/placer.py"); s = p.read_text()
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep('''                 pair_w: float = 1.0, anchor_w: float = 1e-3):''',
    '''                 pair_w: float = 1.0, anchor_w: float = 1e-3, edge_clr: float = 0.0):''')
rep('''        self.edge_band, self.anchor_w = edge_band, anchor_w
''', '''        self.edge_band, self.anchor_w = edge_band, anchor_w
        self.edge_clr = edge_clr  # v5: copper-to-edge clearance (mm) a free part's pads keep from the outline; 0 = off
''')
rep('''        self.occ = [np.zeros((self.H, self.W), dtype=np.int16) for _ in range(2)]
        n = len(prob.free)
''', '''        # v5 (edge_clr > 0): integral image of "outside or on an outline/hole edge" cells, padded with blocked cells
        self.ec_rects = None
        if prob.edge_clr > 0:
            ins = _even_odd(prob.dump["area"], self.ox, self.oy, g, self.H, self.W)
            bad = ~ins | _edge_cells(prob.dump["area"], self.ox, self.oy, g, self.H, self.W)
            self.ecP = int(math.ceil(prob.edge_clr / g)) + 3
            PB = np.pad(bad.astype(np.int32), self.ecP, constant_values=1)
            self.ecS = np.zeros((PB.shape[0] + 1, PB.shape[1] + 1), dtype=np.int32)
            np.cumsum(np.cumsum(PB, axis=0, dtype=np.int32), axis=1, out=self.ecS[1:, 1:])
            self.ec_rects = []
        self.edge_fb = {}  # part index -> True when its last placement ignored the edge clearance (no room)
        self.occ = [np.zeros((self.H, self.W), dtype=np.int16) for _ in range(2)]
        n = len(prob.free)
''')
rep('''            self.hw.append(row)
            self.th.append(trow)
''', '''            self.hw.append(row)
            self.th.append(trow)
            if self.ec_rects is not None:
                erow = []
                e = prob.edge_clr
                for v in p["var"]:
                    bx = v["box"]
                    rects = set()
                    for t in v.get("cu", []):
                        rects.add((int(math.floor((m + t[0] - bx[0] - e) / g + EPS)),
                                   int(math.floor((m + t[1] - bx[1] - e) / g + EPS)),
                                   int(math.ceil((m + t[2] - bx[0] + e) / g - EPS)),
                                   int(math.ceil((m + t[3] - bx[1] + e) / g - EPS))))
                    rects = sorted(rects)
                    if len(rects) > MAX_TH:
                        k = int(math.ceil(len(rects) / MAX_TH))
                        rects = [(min(q[0] for q in rects[a:a + k]), min(q[1] for q in rects[a:a + k]),
                                  max(q[2] for q in rects[a:a + k]), max(q[3] for q in rects[a:a + k]))
                                 for a in range(0, len(rects), k)]
                    erow.append(rects)
                self.ec_rects.append(erow)
''')
rep('''    def best(self, k, nb):
        if self.bands and self.p.big[k]:
            for m in self.bands:
                r = self._best(k, nb, m)
                if r is not None:
                    return r
        return self._best(k, nb, None)

    def _best(self, k, nb, band):''', '''    def best(self, k, nb):
        for edge in ((True, False) if self.ec_rects is not None else (False,)):
            if self.bands and self.p.big[k]:
                for m in self.bands:
                    r = self._best(k, nb, m, edge)
                    if r is not None:
                        self.edge_fb[k] = self.ec_rects is not None and not edge
                        return r
            r = self._best(k, nb, None, edge)
            if r is not None:
                self.edge_fb[k] = self.ec_rects is not None and not edge
                return r
        return None

    def _best(self, k, nb, band, edge=False):''')
rep('''            if not feas.any():
                continue
            X = self.ox''', '''            if edge and feas.any():
                P, S2 = self.ecP, self.ecS
                for a0, b0, a1, b1 in self.ec_rects[k][r]:
                    if not feas.any():
                        break
                    c3 = (S2[P + b1:P + b1 + nj, P + a1:P + a1 + ni] - S2[P + b0:P + b0 + nj, P + a1:P + a1 + ni]
                          - S2[P + b1:P + b1 + nj, P + a0:P + a0 + ni] + S2[P + b0:P + b0 + nj, P + a0:P + a0 + ni])
                    feas &= c3 == 0
            if not feas.any():
                continue
            X = self.ox''')
rep('''def place(input_pcb: str, fixed_json: str, out_pcb: str, budget_s: float = 300.0, channel: float = 0.0,
          spread: float = 0.0, ic_margin: float = 0.0, edge_band: float = 0.0, pair_w: float = 1.0,
          anchor_w: float = 1e-3, sweeps_max: int = 8) -> dict:
    t0 = time.time()''', '''def place(input_pcb: str, fixed_json: str, out_pcb: str, budget_s: float = 300.0, channel: float = 0.0,
          spread: float = 0.0, ic_margin: float = 0.0, edge_band: float = 0.0, pair_w: float = 1.0,
          anchor_w: float = 1e-3, sweeps_max: int = 8, copper_edge: bool = False) -> dict:
    """copper_edge (v5): free parts' pads keep the board's copper-to-edge clearance from the outline; a part with no
    such cell is placed as v4 would and counted (summary edge_fallback). Off = placement-v4's code path exactly."""
    t0 = time.time()
    if copper_edge:
        try:
            s = _place(input_pcb, fixed_json, out_pcb, budget_s, channel, spread, ic_margin, edge_band, pair_w,
                       anchor_w, sweeps_max, True)
            return s
        except NoRoom:  # no legal placement with the clearance on any rung: v4's behaviour
            left = budget_s - (time.time() - t0)
            if left < 5:
                raise
            s = _place(input_pcb, fixed_json, out_pcb, left, channel, spread, ic_margin, edge_band, pair_w,
                       anchor_w, sweeps_max, False)
            s["edge_clr"] = 0.0
            s["edge_fallback"] = "all"
            return s
    return _place(input_pcb, fixed_json, out_pcb, budget_s, channel, spread, ic_margin, edge_band, pair_w,
                  anchor_w, sweeps_max, False)


def _place(input_pcb, fixed_json, out_pcb, budget_s, channel, spread, ic_margin, edge_band, pair_w, anchor_w,
           sweeps_max, copper_edge) -> dict:
    t0 = time.time()''')
rep('''    prob = Problem(dump, 0.0, 0.0, edge_band, pair_w, anchor_w)
    summary["free"]''', '''    ecl = float(dump.get("edge_clr", 0.0)) if copper_edge else 0.0
    prob = Problem(dump, 0.0, 0.0, edge_band, pair_w, anchor_w, ecl)
    summary["free"]''')
rep('''ic_margin * min(1.0, ch / channel) if channel > 0 else 0.0, edge_band, pair_w, anchor_w)''',
    '''ic_margin * min(1.0, ch / channel) if channel > 0 else 0.0, edge_band, pair_w, anchor_w, ecl)''')
rep('''                   seconds=round(time.time() - t0, 1))
    return summary


def main''', '''                   seconds=round(time.time() - t0, 1))
    if copper_edge:
        summary.update(edge_clr=ecl, edge_fallback=sum(1 for v in pl.edge_fb.values() if v))
    return summary


def main''')
rep('''    a = ap.parse_args(argv)''', '''    ap.add_argument("--copper-edge", action="store_true", help="v5: free parts' pads keep the board's copper-to-edge clearance from the outline (a part with no such cell is placed as v4 and counted); off = v4")
    a = ap.parse_args(argv)''')
rep('''                  a.anchor_w, a.sweeps)''', '''                  a.anchor_w, a.sweeps, a.copper_edge)''')
p.write_text(s)
