p = 'router/place/placer.py'
s = open(p).read()


def rep(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:60]
    s = s.replace(a, b, n)


rep("def _best(self, k, nb, band, edge=False, nl=False, only=None):",
    "def _best(self, k, nb, band, edge=False, nl=False, only=None, near=None, topn=0):")
rep("        res = None\n        ax, ay = self.p.anchor\n        for r in (range(4)",
    "        res = None\n        allc = []\n        ax, ay = self.p.anchor\n        for r in (range(4)")
rep("            tot = np.where(feas, cy[:, None] + cx[None, :], np.inf)\n            idx = int(np.argmin(tot))",
    """            if near is not None:  # pcb-80j5: corner positions inside near = (x0, y0, x1, y1) only
                feas = feas & ((X >= near[0]) & (X <= near[2]))[None, :] & ((Y >= near[1]) & (Y <= near[3]))[:, None]
                if not feas.any():
                    continue
            tot = np.where(feas, cy[:, None] + cx[None, :], np.inf)
            if topn:
                flat = tot.ravel()
                m = min(topn, int(np.isfinite(flat).sum()))
                for idx in np.argpartition(flat, m - 1)[:m]:
                    j, i = divmod(int(idx), ni)
                    allc.append((float(flat[idx]), r, i, j))
                continue
            idx = int(np.argmin(tot))""")
rep("""                res = (c, r, i, j)
        return res
""", """                res = (c, r, i, j)
        if topn:
            return sorted(allc)[:topn]
        return res
""")
rep("slot_swap: bool = False) -> dict:\n    \"\"\"copper_edge",
    "slot_swap: bool = False, corridor_room: bool = False, corridor_stats: bool = False) -> dict:\n    \"\"\"copper_edge")
s = s.replace("required, share_w, slot_swap)", "required, share_w, slot_swap, corridor_room, corridor_stats)")
rep("required=None, share_w=1.0, slot_swap=False) -> dict:",
    "required=None, share_w=1.0, slot_swap=False,\n           corridor_room=False, corridor_stats=False) -> dict:")
rep("    dump = pcb_ops.dump(input_pcb, fixed_json, netless=copper_contact)",
    "    want_cr = bool((corridor_room or corridor_stats) and required)\n"
    "    dump = pcb_ops.dump(input_pcb, fixed_json, netless=copper_contact, pad_keys=want_cr)")
rep("    contact = pl.repair() if copper_contact and pl.nl_on else None  # v6: only parts in contact move\n",
    """    contact = pl.repair() if copper_contact and pl.nl_on else None  # v6: only parts in contact move
    if want_cr:  # pcb-80j5: stats only (no move) unless corridor_room
        from router.place import corridor_room as cr
        if cr.setup(pl, required):
            if corridor_room:
                summary["corridor"] = cr.room(pl, min(deadline, time.time() + max(5.0, (deadline - time.time()) * 0.8)))
            else:
                ng, npl, ln, _l = cr.score(pl)
                summary["corridor"] = {"groups": ng, "placed_after": npl, "len_after": round(ln, 1)}
        else:
            summary["corridor"] = {"error": "no pad keys or no required connections"}
""")
rep('    ap.add_argument("--slot-swap"',
    '    ap.add_argument("--corridor-room", action="store_true", help="pcb-80j5 (v9): needs --required; parts at the ends of groups with no corridor try nearby legal cells and turns, kept when corridors placed rise and required length rises <= 2%%; off = v4..v8")\n    ap.add_argument("--slot-swap"')
open(p, 'w').write(s)
