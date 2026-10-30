"""E239: patch spine.py so each bus tries both leaving sides at both ends and keeps the shortest spine"""
p = "router/core/spine.py"
s = open(p).read()
s = s.replace("    return tuple(max(cands, key=room))", "    return [tuple(v) for v in sorted(cands, key=room, reverse=True)][:2]")
a = s.index("        pa_dir, pb_dir = _leave")
b = s.index("        rep = dict(bus=")
new = '''        cand_a, cand_b = _leave(ea, ca, D, x0, y0, RES), _leave(eb, cb, D, x0, y0, RES)
        spread = max([math.dist(e, ca) for e in ea] + [math.dist(e, cb) for e in eb])
        la = ESC + max(spread - hw, 0.0) + 1.0   # pins go straight out ESC mm, then at <= 45 deg into the ribbon
        global FUNNEL
        FUNNEL = la + 1.0
        pts, why, bestlen = None, "no room", 1e18
        for pa_dir in cand_a:
            for pb_dir in cand_b:
                sa = (ca[0] + pa_dir[0] * ESC, ca[1] + pa_dir[1] * ESC)
                sb = (cb[0] + pb_dir[0] * ESC, cb[1] + pb_dir[1] * ESC)
                q, w_ = spine_search(D, x0, y0, nx, ny, hw, rowhw, sa, sb, sl, gl, [ca, cb], [(sa, pa_dir), (sb, pb_dir)])
                if q is not None:
                    L_ = sum(math.dist(u[:2], v[:2]) for u, v in zip(q, q[1:])) + VIA_COST * sum(u[2] != v[2] for u, v in zip(q, q[1:]))
                    if L_ < bestlen:
                        bestlen, pts, why, bd_ = L_, q, w_, (pa_dir, pb_dir)
                elif pts is None:
                    why = w_
        if pts is not None:
            pa_dir, pb_dir = bd_
'''
s = s[:a] + new + s[b:]
open(p, "w").write(s)
