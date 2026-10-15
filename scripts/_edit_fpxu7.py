p = 'router/fr_keepout/lanes.py'
s = open(p).read()
s = s.replace("    def violations(self, poly, layer, net):", "    def violations(self, poly, layer, net, exempt=()):")
s = s.replace("""            for rect, ly in self.pads:
                if ly and layer not in ly:
                    continue
                if seg_rect""", """            for rect, ly in self.pads:
                if ly and layer not in ly:
                    continue
                if any(rect[0] - 1e-3 <= e[0] <= rect[2] + 1e-3 and rect[1] - 1e-3 <= e[1] <= rect[3] + 1e-3 for e in exempt):
                    continue
                if seg_rect""")
s = s.replace("def draw_lanes(d, gs, grid, placed, by_id, side_mid, trim=1):", "def draw_lanes(d, gs, grid, placed, by_id, side_mid, trim=1, stubs=True):")
s = s.replace("""            net = by_id[cid]["net"]
            v = ck.violations(poly, p["layer"], net)
""", """            net = by_id[cid]["net"]
            ex = ()
            if stubs:
                full = _pad_to_pad(ck, poly, p["layer"], net, by_id[cid]["a"], by_id[cid]["b"])
                if full is None:
                    st["dropped_stub"] = st.get("dropped_stub", 0) + 1
                    continue
                poly = full
                ex = (poly[0], poly[-1])
            v = ck.violations(poly, p["layer"], net, exempt=ex)
""")
s = s.replace("def recount(d, lanes):", '''def _pad_on_layer(ck, pt, layer):
    hit = [ly for rect, ly in ck.pads if rect[0] - 1e-3 <= pt[0] <= rect[2] + 1e-3 and rect[1] - 1e-3 <= pt[1] <= rect[3] + 1e-3]
    return bool(hit) and all((not ly) or layer in ly for ly in hit)


def _stub_options(P, Q):
    dx, dy = Q[0] - P[0], Q[1] - P[1]
    opts = [[P, Q]]
    m = min(abs(dx), abs(dy))
    if m > 1e-6:
        sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
        opts.append([P, (P[0] + sx * m, P[1] + sy * m), Q])
        opts.append([P, (Q[0] - sx * m, Q[1] - sy * m), Q])
    return opts


def _pad_to_pad(ck, poly, layer, net, a, b):
    """extend the lane at both ends to its connection's pads; None unless a legal full path exists."""
    if not (_pad_on_layer(ck, a, layer) and _pad_on_layer(ck, b, layer)):
        return None

    def dist(p, q):
        return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
    if dist(a, poly[0]) + dist(b, poly[-1]) > dist(b, poly[0]) + dist(a, poly[-1]):
        a, b = b, a
    ex = (a, b)
    h = t = None
    for o in _stub_options(a, poly[0]):
        if ck.violations(o, layer, net, exempt=ex) == 0:
            h = o
            break
    if h is None:
        return None
    for o in _stub_options(poly[-1], b):
        if ck.violations(o, layer, net, exempt=ex) == 0:
            t = o
            break
    if t is None:
        return None
    return merge_collinear(h[:-1] + list(poly) + t[1:])


def recount(d, lanes):''')
s = s.replace("""        n += ck.violations(ln["poly"], ln["layer"], ln["net"])
        ck""", """        n += ck.violations(ln["poly"], ln["layer"], ln["net"], exempt=(ln["poly"][0], ln["poly"][-1]))
        ck""")
open(p, 'w').write(s)
