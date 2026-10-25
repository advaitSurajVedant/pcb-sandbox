p="router/bundle_finish/blocked.py"
s=open(p).read()
s=s.replace('''        self._bundles()
        self.hard =''','''        self.holes = []   # E101: (x, y, drill radius, is NPTH) of every pad with a hole
        if os.environ.get("BUNDLE_HOLES"):
            ds = b.GetDesignSettings()
            self.hc = max(getattr(ds, "m_HoleClearance", 0) or 0, getattr(ds, "m_HoleToHoleMin", 0) or 0, int(0.25 * MM)) / MM
            for fp in b.GetFootprints():
                for pd in fp.Pads():
                    dr = pd.GetDrillSize()
                    if dr.x > 0:
                        q = pd.GetPosition()
                        self.holes.append((q.x / MM, q.y / MM, max(dr.x, dr.y) / MM / 2,
                                           pd.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH))
        self._bundles()
        self.hard =''',1)
s=s.replace('''        nov = [binary_dilation((hard[L] > 0) | (soft[L] > 0), st) for L in (0, 1)]''','''        nov = [binary_dilation((hard[L] > 0) | (soft[L] > 0), st) for L in (0, 1)]
        for hx, hy, hr, npth in self.holes:   # E101: holes keep vias (and, NPTH, tracks) away
            for R, tgt in ((hr + self.via / 2 + self.hc, nov), (hr + self.w / 2 + self.hc, hard if npth else None)):
                if tgt is None:
                    continue
                cx, cy = (hx - self.x0) / cell, (hy - self.y0) / cell
                n = int(R / cell) + 1
                for x in range(max(0, int(cx) - n), min(self.nx, int(cx) + n + 1)):
                    for y in range(max(0, int(cy) - n), min(self.ny, int(cy) + n + 1)):
                        if math.hypot((x + .5) * cell - (hx - self.x0), (y + .5) * cell - (hy - self.y0)) <= R:
                            if tgt is nov:
                                nov[0][x, y] = nov[1][x, y] = True
                            else:
                                hard[:, x, y] += 1''',1)
s=s.replace("import math\n","import math\nimport os\n",1)
open(p,"w").write(s)

p="router/bundle_finish/finish.py"
s=open(p).read()
s=s.replace('''def drc(path):
''','''def refill(path):
    """E101: refill every zone in place, as the scorer does before its DRC (the stored fill is stale after new copper)."""
    if not os.environ.get("BUNDLE_REFILL"):
        return
    b = pcbnew.LoadBoard(str(path))
    zs = [z for z in b.Zones() if not z.GetIsRuleArea()]
    if zs:
        pcbnew.ZONE_FILLER(b).Fill(zs)
        pcbnew.SaveBoard(str(path), b)


def drc(path):
''',1)
s=s.replace('''    _sidecars(src, work)
    base = drc(work)''','''    _sidecars(src, work)
    refill(work)
    base = drc(work)''',1)
s=s.replace('''            rep = drc(tmp)''','''            refill(tmp)
            rep = drc(tmp)''',1)
open(p,"w").write(s)
