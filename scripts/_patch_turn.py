"""One-off patcher for pcb-0lqp step 2: adds the turn rule (Placer.turn_pass) to router/place/placer.py."""
f = 'router/place/placer.py'
s = open(f).read()
assert 'turn_pass' not in s
s = s.replace("""        self.dump = dump
        self.parts = dump["parts"]""", """        self.dump = dump
        self.share = share if (share and share_w != 1.0) else None  # pcb-0lqp: turn rule on with the weights
        self.parts = dump["parts"]""", 1)
s = s.replace("""    def _best(self, k, nb, band, edge=False, nl=False):""",
              """    def _best(self, k, nb, band, edge=False, nl=False, only=None):""", 1)
s = s.replace("""        for r in range(4):
            w, h = self.hw[k][r]
            if w > self.W or h > self.H:
                continue
            cnt = S[h:""", """        for r in (range(4) if only is None else (only,)):
            w, h = self.hw[k][r]
            if w > self.W or h > self.H:
                continue
            cnt = S[h:""", 1)
new = '''    def _abs_pads(self, q, pos, fixed=None):
        """{net: [(x, y)]} of a free part (index q at pos) or of a fixed part (dict `fixed`)."""
        if fixed is not None:
            d = defaultdict(list)
            for n, x, y in fixed["pads"]:
                d[n].append((x, y))
            return d
        r, i, j = pos
        p = self.p.free[q]
        cx, cy = self.corner(i, j)
        m, bx = self.p.mg[q], p["var"][r]["box"]
        d = defaultdict(list)
        for n, x, y in p["var"][r]["pads"]:
            d[n].append((cx + x - bx[0] + m, cy + y - bx[1] + m))
        return d

    @staticmethod
    def _lines(a, b):
        """straight lines from each pad of a to the nearest pad of b, per shared net (capped)."""
        out = []
        for n, pa in a.items():
            pb = b.get(n)
            if not pb:
                continue
            for x, y in pa[:12]:
                q = min(pb, key=lambda t: (t[0] - x) ** 2 + (t[1] - y) ** 2)
                out.append(((x, y), q))
        return out[:60]

    @staticmethod
    def crossings(lines):
        def o(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        n = 0
        for u in range(len(lines)):
            a, b = lines[u]
            for v in range(u + 1, len(lines)):
                c, d = lines[v]
                if a in (c, d) or b in (c, d):
                    continue
                if o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0:
                    n += 1
        return n

    def turn_pass(self):
        """pcb-0lqp turn rule: for each part pair sharing >= SHARE_MIN required connections, the smaller part takes the
        turn with the fewest crossings of the straight lines between the pair's shared pads (tie: shortest length),
        at its best legal cell for that turn. Returns the number of parts turned."""
        prob, share = self.p, self.p.share
        if not share:
            return 0
        idx = {p["uuid"]: q for q, p in enumerate(prob.free)}
        fixed = {p["uuid"]: p for p in prob.fixed}

        def npad(p):
            return len(p["var"][0]["pads"]) if p["free"] else len(p["pads"])
        turned = 0
        for k, p in enumerate(prob.free):
            if self.pos[k] is None or len(p["var"]) < 2:
                continue
            partners = []
            for u2, c in share.get(p["uuid"], {}).items():
                if c < SHARE_MIN:
                    continue
                if u2 in idx:
                    q = prob.free[idx[u2]]
                    if (npad(q), u2) <= (npad(p), p["uuid"]) or self.pos[idx[u2]] is None:
                        continue  # k is not the smaller part
                    partners.append(self._abs_pads(idx[u2], self.pos[idx[u2]]))
                elif u2 in fixed:
                    if npad(fixed[u2]) <= npad(p):
                        continue
                    partners.append(self._abs_pads(None, None, fixed[u2]))
            if not partners:
                continue

            def score(pos, k=k, partners=partners):
                mine = self._abs_pads(k, pos)
                cr, ln = 0, 0.0
                for pr in partners:
                    L = self._lines(mine, pr)
                    cr += self.crossings(L)
                    ln += sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in L)
                return (cr, ln)

            old = self.pos[k]
            best = (score(old), old)
            self._add(k, old, -1)
            nb = self._net_boxes(k)
            for r in range(len(p["var"])):
                if r == old[0]:
                    continue
                res = self._best(k, nb, None, False, False, only=r)
                if res is None:
                    continue
                cand = (res[1], res[2], res[3])
                sc = score(cand)
                if sc < best[0]:
                    best = (sc, cand)
            new = best[1]
            self.pos[k] = new
            self._add(k, new, 1)
            turned += new != old
        return turned

    def plan(self):
        out = {}'''
s = s.replace("""    def plan(self):
        out = {}""", new, 1)
s = s.replace("""    sweeps = pl.refine(sweeps_max)
""", """    sweeps = pl.refine(sweeps_max)
    turned = pl.turn_pass() if prob.share else 0  # pcb-0lqp turn rule (flag on only)
    if prob.share:
        summary["turned"] = turned
""", 1)
open(f, 'w').write(s)
print("patched")
