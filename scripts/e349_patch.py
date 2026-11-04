p = 'router/fr_keepout/e340_replay_lay.py'
s = open(p).read()
anchor = "        pieces, vs = dp\n"
assert s.count(anchor) == 1
new = anchor + '''        if _os.environ.get("E349_PLAIN") == "1":   # E349: plain layer rule instead of the designer's layers and via spots
            pieces, vs = _plain(C, uw, p, q, P, Q, pieces, arm)
'''
s = s.replace(anchor, new)
fn = '''

def _plain(C, uw, p, q, P, Q, pieces, arm):
    """each leg on its start pad's layer (through-hole: the layer most of the group's pads use); one via 1.5 mm from the end pad
    only if the end pad is on the other layer. R: designer's xy kept; S: straight [P, Q] for our search."""
    def lay(pd):
        f, b = pd.IsOnLayer(C.F_Cu), pd.IsOnLayer(C.B_Cu)
        return C.F_Cu if f and not b else C.B_Cu if b and not f else None
    cnt = {C.F_Cu: 0, C.B_Cu: 0}
    for u in uw:
        for pd in (u[2], u[3]):
            l_ = lay(pd)
            if l_ is not None:
                cnt[l_] += 1
    maj = C.F_Cu if cnt[C.F_Cu] >= cnt[C.B_Cu] else C.B_Cu
    L0 = lay(p) or maj
    L1 = lay(q) or L0
    if arm == "S":
        pts = [P, Q]
    else:
        pts = []
        for pp, _ in pieces:
            for x in pp:
                if not pts or math.hypot(x[0] - pts[-1][0], x[1] - pts[-1][1]) > 1e-4:
                    pts.append(x)
    if L0 == L1:
        return [(pts, L0)], []
    # split at the point 1.5 mm (path length) from Q
    acc, i = 0.0, len(pts) - 1
    while i > 0 and acc < 1.5:
        acc += math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); i -= 1
    if i == 0 or i == len(pts) - 1:
        i = max(1, len(pts) - 2) if len(pts) > 2 else None
    if i is None:   # two-point path: via at 1.5 mm from Q along it (or the midpoint if shorter)
        d = math.hypot(Q[0] - P[0], Q[1] - P[1]) or 1.0
        t = max(0.5, 1 - 1.5 / d) if d > 3 else 0.5
        v = (P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t)
        return [([P, v], L0), ([v, Q], L1)], [v]
    v = pts[i]
    return [(pts[:i + 1], L0), (pts[i:], L1)], [v]
'''
s = s.replace("\n\n_LEGS = []", fn + "\n\n_LEGS = []", 1)
open(p, 'w').write(s)
p = 'router/e346_run.py'
s = open(p).read()
s = s.replace("if __name__", '''m.ARMS["SN"] = dict(m.ARMS["SP"], E349_PLAIN="1")   # E349: plain layer rule, our search
m.ARMS["RN"] = dict(m.ARMS["P2"], E349_PLAIN="1")   # E349: designer xy, plain layer rule
if __name__''', 1)
open(p, 'w').write(s)
