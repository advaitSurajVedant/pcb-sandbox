import re
p = "router/fr_keepout/snap_ends.py"
s = open(p).read()
helper = '''
    def _rect_d(x, y, p):
        return math.hypot(max(abs(x - p[0]) - p[3], 0.0), max(abs(y - p[1]) - p[4], 0.0))

    def fanout(nn, lay, w, x, y):
        """E394 step 3 (env PCB_E394_FANOUT=1): stub on the pad's own layer from the pad centre straight out of the pad row
        (away from the centroid of pads within 6 mm, along the pad's long axis) to the nearest point where a via fits.
        -> (layer, (vx, vy)) or None. Stub and the trunk's extension are checked sample by sample (50 um)."""
        mine = [p for p in pads.get(nn, []) if math.hypot(p[0] - x, p[1] - y) <= 1.0 and p[2]]
        if not mine or vname is None:
            return None
        pd = mine[0]
        slay = sorted(pd[2])[0]
        near = [q for ps in pads.values() for q in ps if math.hypot(q[0] - x, q[1] - y) <= 6000.0]
        if not near:
            return None
        cx, cy = sum(q[0] for q in near) / len(near), sum(q[1] for q in near) / len(near)
        ux, uy = (1.0, 0.0) if pd[3] >= pd[4] else (0.0, 1.0)
        if (x - cx) * ux + (y - cy) * uy < 0:
            ux, uy = -ux, -uy
        hw = float(w) / 2
        for k in range(1, 61):
            d = 50.0 * k
            vx, vy = x + ux * d, y + uy * d
            if d < pd[3] * abs(ux) + pd[4] * abs(uy):
                continue  # the via must sit beyond the pad end
            ok = via_fits(nn, vx, vy)
            for j in range(0, k + 1):
                if not ok:
                    break
                sx, sy = x + ux * 50.0 * j, y + uy * 50.0 * j
                for n2, ps in pads.items():
                    if n2 != nn and any(_rect_d(sx, sy, q) < hw + clr and (not q[2] or slay in q[2] or lay in q[2]) for q in ps):
                        ok = False
                        break
                if ok:
                    for n2, ly2, hw2, pts in allwires:
                        if n2 != nn and ly2 in (slay, lay) and any(_seg_d(sx, sy, pts[i], pts[i + 1]) < hw + hw2 + clr for i in range(len(pts) - 1)):
                            ok = False
                            break
            if ok:
                return slay, (vx, vy)
        return None
'''
s = s.replace("    def fix(m):\n", helper + "\n    def fix(m):\n", 1)
old = "        for i in (0, len(v) - 2):\n            if bad(i) and via_fits(nn, v[i], v[i + 1]):"
new = '''        fan = os.environ.get("PCB_E394_FANOUT") == "1"
        for i in (len(v) - 2, 0):  # end first so the start index stays valid
            if fan and bad(i) and not via_fits(nn, v[i], v[i + 1]):
                r = fanout(nn, lay, w, v[i], v[i + 1])
                if r is None:
                    st["fanout_failed"] = st.get("fanout_failed", 0) + 1
                    continue
                slay, (vx, vy) = r
                added.append((nn, vx, vy))
                st["fanout"] = st.get("fanout", 0) + 1
                st.setdefault("stubs", []).append((nn, slay, v[i], v[i + 1], vx, vy, float(w)))
                extra += "\\n    (via %s %.1f %.1f (net %s)%s)" % (vname, vx, vy, net, post)
                extra += "\\n    (wire (path %s %s  %.1f %.1f %.1f %.1f)(net %s)%s)" % (slay, w, v[i], v[i + 1], vx, vy, net, post)
                if i == 0:
                    v = [vx, vy] + v
                else:
                    v = v + [vx, vy]
        for i in (0, len(v) - 2):
            if bad(i) and via_fits(nn, v[i], v[i + 1]):'''
assert old in s
s = s.replace(old, new, 1)
s = s.replace("import math\nimport re", "import math\nimport os\nimport re", 1)
open(p, "w").write(s)
