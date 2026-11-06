import re
p="router/fr_keepout/snap_ends.py"
s=open(p).read()
s=s.replace("""            if ok:
                return slay, (vx, vy)
        return None

    def fix(m):""","""            if ok:
                return slay, (vx, vy), None
        if os.environ.get("PCB_E394_DOGLEG") != "1":
            return None
        # dogleg: straight L along the pad axis, then a 45-degree bend of length t to either side
        def sample_ok(sx, sy):
            for n2, ps in pads.items():
                if n2 != nn and any(_rect_d(sx, sy, q) < hw + clr and (not q[2] or slay in q[2] or lay in q[2]) for q in ps):
                    return False
            if any(n2 != nn and math.hypot(sx - a, sy - b) < hw + vr + clr for n2, vs in vias.items() for a, b, _ in vs):
                return False
            if any(n2 != nn and math.hypot(sx - a, sy - b) < hw + vr + clr for n2, a, b in added):
                return False
            for n2, ly2, hw2, pts in allwires:
                if n2 != nn and ly2 in (slay, lay) and any(_seg_d(sx, sy, pts[i], pts[i + 1]) < hw + hw2 + clr for i in range(len(pts) - 1)):
                    return False
            return True
        padend = pd[3] * abs(ux) + pd[4] * abs(uy)
        nx_, ny_ = -uy, ux
        cands = []
        for L in range(0, 2001, 100):
            for t in range(300, 2001, 100):
                for sd in (1, -1):
                    cands.append((L + 1.414 * t, L, t, sd))
        cands.sort()
        for _, L, t, sd in cands:
            bx, by = x + ux * L, y + uy * L
            r = t / 1.414
            vx, vy = bx + ux * r + nx_ * sd * r, by + uy * r + ny_ * sd * r
            if L + r < padend:
                continue
            if not via_fits(nn, vx, vy):
                continue
            n1 = int(L // 50) + 1
            n2_ = int(t // 50) + 1
            pts_ = [(x + ux * L * i / n1, y + uy * L * i / n1) for i in range(n1 + 1)]
            pts_ += [(bx + (vx - bx) * i / n2_, by + (vy - by) * i / n2_) for i in range(1, n2_ + 1)]
            if all(sample_ok(a, b) for a, b in pts_):
                return slay, (vx, vy), ((bx, by) if L > 0 else None)
        return None

    def fix(m):""")
s=s.replace("slay, (vx, vy) = r\n","slay, (vx, vy), bend = r\n")
s=s.replace("""(nn, slay, v[i], v[i + 1], vx, vy, float(w)))""","""(nn, slay, v[i], v[i + 1], vx, vy, float(w)))
                if bend:
                    st["doglegs"] = st.get("doglegs", 0) + 1""")
s=s.replace("""(wire (path %s %s  %.1f %.1f %.1f %.1f)(net %s)%s)" % (slay, w, v[i], v[i + 1], vx, vy, net, post)""","""(wire (path %s %s  %.1f %.1f %s%.1f %.1f)(net %s)%s)" % (slay, w, v[i], v[i + 1], ("%.1f %.1f " % bend) if bend else "", vx, vy, net, post)""")
open(p,"w").write(s)
