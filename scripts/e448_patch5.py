p='router/fr_keepout/lanes.py'
s=open(p).read()
s=s.replace('''def draw_lanes(d, gs,''','''E448_LEAD = float(os.environ.get("PCB_E448_LEAD", "1"))  # lead-in/out length of the gap bend, in grid cells


def _e448_why(ck, tri, layer, net):
    """which check fails for a bend: counts per kind over its two segments (pin->T = lead-in, T->pout = lead-out)."""
    out = {}
    r = ck.w / 2 + ck.c
    x0, y0, x1, y1 = ck.bbox
    for nm, (a, b) in (("in", (tri[0], tri[1])), ("out", (tri[1], tri[2]))):
        for rect, ly in ck.pads:
            if (not ly or layer in ly) and seg_rect(a, b, rect) < r:
                out[nm + ":pad"] = out.get(nm + ":pad", 0) + 1
        for c, e, onet in ck.kept.get(layer, ()):
            need = ck.w + ck.c if onet != net else ck.w
            if seg_seg(a, b, c, e) < need - 1e-6:
                out[nm + ":trunk"] = out.get(nm + ":trunk", 0) + 1
        for q in (a, b):
            if not (x0 + ck.gap <= q[0] <= x1 - ck.gap and y0 + ck.gap <= q[1] <= y1 - ck.gap):
                out[nm + ":bounds"] = out.get(nm + ":bounds", 0) + 1
        for e in ck.edges:
            if seg_seg(a, b, (e[0], e[1]), (e[2], e[3])) < ck.gap:
                out[nm + ":edge"] = out.get(nm + ":edge", 0) + 1
    return out or {"other": 1}


def draw_lanes(d, gs,''',1)
s=s.replace('''np_, tri = _e448_bend(poly, mid, T, grid.cell)
                    if np_ is None or ck.violations(list(tri), p["layer"], net) or len(np_) < 2:
                        continue''','''np_, tri = _e448_bend(poly, mid, T, grid.cell * E448_LEAD)
                    if np_ is None:
                        st.setdefault("e448_why", {})["nobend"] = st.get("e448_why", {}).get("nobend", 0) + 1
                        continue
                    if ck.violations(list(tri), p["layer"], net) or len(np_) < 2:
                        for k_, v_ in _e448_why(ck, tri, p["layer"], net).items():
                            w_ = st.setdefault("e448_why", {})
                            w_[k_] = w_.get(k_, 0) + v_
                        continue''',1)
open(p,'w').write(s)
