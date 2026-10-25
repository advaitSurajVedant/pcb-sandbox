import re
p='router/bundle_core/core.py'
s=open(p).read()
s=s.replace('''WHOLE_ONLY = True  # E059: a bundle with any member left open goes to Freerouting whole
''','''WHOLE_ONLY = True  # E059: a bundle with any member left open goes to Freerouting whole
import os
PER_LANE = os.environ.get("PCB_E091", "0") == "1"  # E091: a lane that failed drops alone; its ribbon keeps the rest
''')
s=s.replace('''    made = {ln["conn"] for ln in lanes}
    bad = set()
    for g in rb:
        if any(c not in made for c in g["conns"]):
            bad |= set(g["conns"])''','''    made = {ln["conn"] for ln in lanes}
    bad = set()
    for g in rb:
        if not PER_LANE and any(c not in made for c in g["conns"]):
            bad |= set(g["conns"])''')
open(p,'w').write(s)
p='router/bundle_core/stubs.py'
s=open(p).read()
s=s.replace('''def make_pad_to_pad(ix_holder):''','''import os
ESCAPE = os.environ.get("PCB_E091", "0") == "1"  # E091: a failed pad gets a straight exit from its centre


def _pad_rect(ck, P):
    best = None
    for rect, _ly in ck.pads:
        if rect[0] - 1e-3 <= P[0] <= rect[2] + 1e-3 and rect[1] - 1e-3 <= P[1] <= rect[3] + 1e-3:
            if best is None or (rect[2] - rect[0]) * (rect[3] - rect[1]) < (best[2] - best[0]) * (best[3] - best[1]):
                best = rect
    return best


def escape(ck, layer, net, P, Q, exempt):
    """Straight exit from pad centre P along the pad's long axis (both ways, growing length) then straight to Q or
    with one more bend; on `layer`, no via. Legal by ck.violations or None."""
    rect = _pad_rect(ck, P)
    if rect is None:
        return None
    w, h = rect[2] - rect[0], rect[3] - rect[1]
    axes = [(1, 0), (-1, 0)] if w >= h else [(0, 1), (0, -1)]
    st = (ck.w + ck.c) / 2
    for u in axes:
        for k in range(1, 25):
            E = (P[0] + u[0] * k * st, P[1] + u[1] * k * st)
            for path in ([P, E, Q], [P, E, (Q[0], E[1]), Q], [P, E, (E[0], Q[1]), Q]):
                path = merge_collinear(path)
                if len(path) >= 2 and ck.violations(path, layer, net, exempt=exempt) == 0:
                    return path
    return None


def make_pad_to_pad(ix_holder):''')
s=s.replace('''        h = stub(ck, ix, layer, net, a, poly[0], ex)
        if h is None:''','''        h = stub(ck, ix, layer, net, a, poly[0], ex)
        if h is None and ESCAPE:
            h = escape(ck, layer, net, a, poly[0], ex)
            if h is not None:
                ix_holder["esc_head"] = ix_holder.get("esc_head", 0) + 1
        if h is None:''')
s=s.replace('''        t = stub(ck, ix, layer, net, b, poly[-1], ex)
        if t is None:''','''        t = stub(ck, ix, layer, net, b, poly[-1], ex)
        if t is None and ESCAPE:
            t = escape(ck, layer, net, b, poly[-1], ex)
            if t is not None:
                ix_holder["esc_tail"] = ix_holder.get("esc_tail", 0) + 1
        if t is None:''')
open(p,'w').write(s)
