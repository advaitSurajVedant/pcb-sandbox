"""pcb-ffau: add Placer.slot_swap and the --slot-swap flag to router/place/placer.py (one-off patcher)."""
p = "router/place/placer.py"
s = open(p).read()
meth = '''    def slot_swap(self, max_pass=5, t_end=None):
        """pcb-ffau (placement-v8): exchange the slots of free parts with the same footprint (same side, margin, boxes
        and pad geometry per rotation) when the exchange cuts crossings of the nets' straight minimum-tree lines and
        does not lengthen them. Each part takes the other's (rot, i, j), so legality is unchanged. Returns swaps made."""
        prob = self.p
        groups = defaultdict(list)
        for k, p in enumerate(prob.free):
            if self.pos[k] is None:
                continue
            key = (p["side"], round(prob.mg[k], 4), tuple(
                (tuple(round(c, 3) for c in v["box"]),
                 tuple(sorted((round(x, 3), round(y, 3)) for _n, x, y in v["pads"]))) for v in p["var"]))
            groups[key].append(k)
        groups = [g for g in groups.values() if len(g) >= 2]
        if not groups:
            return 0
        if t_end is None:
            t_end = self.deadline
        pts = defaultdict(dict)  # net -> {owner: [(x, y)]}; owner -1 = fixed parts
        for n, pl in prob.fixed_pins.items():
            pts[n][-1] = [tuple(t) for t in pl]
        for k in range(len(prob.free)):
            if self.pos[k] is None:
                continue
            for n, lst in self._abs_pads(k, self.pos[k]).items():
                pts[n][k] = lst
        cache = {}

        def netlines(n):
            v = cache.get(n)
            if v is None:
                P = list(dict.fromkeys(t for lst in pts[n].values() for t in lst))
                if len(P) < 2 or len(P) > BIG_NET:
                    v = np.zeros((0, 4))
                else:  # Prim minimum spanning tree
                    inn, rest, ed = [P[0]], P[1:], []
                    while rest:
                        bd, bi, bj = None, None, 0
                        for a in inn:
                            for jx, b in enumerate(rest):
                                d = (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
                                if bd is None or d < bd:
                                    bd, bi, bj = d, a, jx
                        b = rest.pop(bj)
                        ed.append((bi[0], bi[1], b[0], b[1]))
                        inn.append(b)
                    v = np.array(ed, dtype=float)
                cache[n] = v
            return v

        def orient(ax, ay, bx, by, cx, cy):
            return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)

        def count(A, B):
            a, b = A[:, None, :], B[None, :, :]
            d1 = orient(a[..., 0], a[..., 1], a[..., 2], a[..., 3], b[..., 0], b[..., 1])
            d2 = orient(a[..., 0], a[..., 1], a[..., 2], a[..., 3], b[..., 2], b[..., 3])
            d3 = orient(b[..., 0], b[..., 1], b[..., 2], b[..., 3], a[..., 0], a[..., 1])
            d4 = orient(b[..., 0], b[..., 1], b[..., 2], b[..., 3], a[..., 2], a[..., 3])
            return (d1 * d2 < 0) & (d3 * d4 < 0)

        def cost(nets):
            S = [netlines(n) for n in nets]
            S = [x for x in S if len(x)]
            if not S:
                return 0, 0.0
            S = np.concatenate(S)
            ns = set(nets)
            O = [netlines(n) for n in pts if n not in ns]
            O = [x for x in O if len(x)]
            c = int(count(S, np.concatenate(O)).sum()) if O else 0
            c += int(np.triu(count(S, S), 1).sum())
            return c, float(np.hypot(S[:, 0] - S[:, 2], S[:, 1] - S[:, 3]).sum())

        def move(k, pos):
            for n in list(pts):
                pts[n].pop(k, None)
            for n, lst in self._abs_pads(k, pos).items():
                pts[n][k] = lst

        made = 0
        for _ in range(max_pass):
            changed = 0
            for g in groups:
                for ia in range(len(g)):
                    for ib in range(ia + 1, len(g)):
                        if time.time() > t_end:
                            return made
                        a, b = g[ia], g[ib]
                        pa, pb = self.pos[a], self.pos[b]
                        na = [n for n in (set(prob.nets_of[a]) | set(prob.nets_of[b])) if n in pts]
                        if not na:
                            continue
                        c0, l0 = cost(na)
                        if c0 == 0:
                            continue
                        move(a, pb)
                        move(b, pa)
                        for n in na:
                            cache.pop(n, None)
                        c1, l1 = cost(na)
                        if c1 < c0 and l1 <= l0 + 1e-9:
                            self._add(a, pa, -1)
                            self._add(b, pb, -1)
                            self.pos[a], self.pos[b] = pb, pa
                            self._add(a, pb, 1)
                            self._add(b, pa, 1)
                            made += 1
                            changed += 1
                        else:
                            move(a, pa)
                            move(b, pb)
                            for n in na:
                                cache.pop(n, None)
            if not changed:
                break
        return made

    def plan(self):'''
s = s.replace("    def plan(self):", meth, 1)
s = s.replace("copper_contact: bool = False, required: str | None = None, share_w: float = 1.0) -> dict:",
              "copper_contact: bool = False, required: str | None = None, share_w: float = 1.0,\n          slot_swap: bool = False) -> dict:", 1)
s = s.replace("anchor_w, sweeps_max, True, copper_contact, required, share_w)", "anchor_w, sweeps_max, True, copper_contact, required, share_w, slot_swap)")
s = s.replace("anchor_w, sweeps_max, False, copper_contact, required, share_w)", "anchor_w, sweeps_max, False, copper_contact, required, share_w, slot_swap)")
s = s.replace("sweeps_max, copper_edge, copper_contact=False, required=None, share_w=1.0) -> dict:",
              "sweeps_max, copper_edge, copper_contact=False, required=None, share_w=1.0, slot_swap=False) -> dict:", 1)
s = s.replace("    contact = pl.repair()", "    if slot_swap:  # pcb-ffau (placement-v8); off = v4..v7 output\n        summary[\"swaps\"] = pl.slot_swap()\n    contact = pl.repair()", 1)
s = s.replace("    a = ap.parse_args(argv)", '    ap.add_argument("--slot-swap", action="store_true", help="pcb-ffau (v8): swap same-footprint free parts between their spots when that cuts crossings of net lines without lengthening them; off = v4..v7")\n    a = ap.parse_args(argv)', 1)
s = s.replace("a.copper_contact, a.required, a.share_w)", "a.copper_contact, a.required, a.share_w, a.slot_swap)")
open(p, "w").write(s)
