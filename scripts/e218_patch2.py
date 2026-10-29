p = "router/core/trunk.py"
s = open(p).read()
old = '''        return narrow(c, ob, bd, plan_pts, accepted, acc, vias_all, grid, prm)
'''
new = '''        # try both (rolling the lists back in between): the narrowed ribbons, or today's polyline; keep the one that lays more
        def snap():
            return accepted[:], acc[:], vias_all[:], {k_: list(v_) for k_, v_ in FIELD[0].laid.items()}

        def back(sn):
            accepted[:], acc[:], vias_all[:] = sn[0][:], sn[1][:], sn[2][:]
            FIELD[0].laid = {k_: list(v_) for k_, v_ in sn[3].items()}
        s0 = snap()
        resn = narrow(c, ob, bd, plan_pts, accepted, acc, vias_all, grid, prm)
        sn = snap()
        back(s0)
        resb = lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, dict(prm, r=0))
        if resn[2]["laid"] > resb[2]["laid"]:
            back(sn)
            return resn
        resb[2]["narrow_lost"] = resn[2]["laid"]
        return resb
'''
assert old in s
s = s.replace(old, new, 1)
open(p, "w").write(s)
