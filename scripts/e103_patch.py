p = "router/fr_keepout/lanes.py"
t = open(p).read()
head = '''import os
PADVIA = os.environ.get("PCB_E103_PADVIA", "") == "1" and os.environ.get("PCB_E100_ORACLE_LAYER", "") == "1"


def _pad_via(ck, ix, d, net, P, ply, toward, why):
    """E103: a through via beside pad P (a pad on layer ply only): the legal spot nearest P, leaning toward `toward`,
    with a straight stub P->via on ply. Returns the via point or None (why counts the refusals by rule)."""
    from router.bundle_core import stubs
    via = d["via"]
    base = math.atan2(toward[1] - P[1], toward[0] - P[0])
    cands = []
    for k in range(28):
        r = 0.25 + 0.1 * k
        for a in range(24):
            ang = a * math.pi / 12
            lean = abs((ang - base + math.pi) % (2 * math.pi) - math.pi)
            cands.append((r + 0.25 * lean, (P[0] + r * math.cos(ang), P[1] + r * math.sin(ang))))
    cands.sort(key=lambda x: x[0])
    n_via = n_stub = 0
    for _, q in cands:
        if not stubs._via_ok(ck, ix, q, net, via):
            n_via += 1
            continue
        if ck.violations([P, q], ply, net, exempt=(P,)):
            n_stub += 1
            continue
        return q
    k = "no_spot:stub_blocked" if n_stub > 0 else "no_spot:via_clearance"
    why[k] = why.get(k, 0) + 1
    return None


def _mark(ck, d, padvias):
    return (len(ck.pads), len(d["padvia_rects"]), len(ck.vias), len(padvias), {ly: len(v) for ly, v in ck.kept.items()})


def _undo(ck, d, padvias, m):
    del ck.pads[m[0]:]
    del d["padvia_rects"][m[1]:]
    del ck.vias[m[2]:]
    del padvias[m[3]:]
    for ly, v in ck.kept.items():
        del v[m[4].get(ly, 0):]


def draw_lanes('''
t = t.replace("def draw_lanes(", head, 1)
t = t.replace('''    ck = Checker(d)
    pitch = ck.w + ck.c
    lanes = []
    st = {"groups"''', '''    d["padvia_rects"] = []
    ck = Checker(d)
    pitch = ck.w + ck.c
    lanes = []
    padvias, pv_why, pv_ix = [], {}, None
    if PADVIA and d.get("via"):
        from router.bundle_core import stubs as _st
        ck.vias = []
        ck.pads = list(ck.pads)
        pv_ix = _st.Index(ck)
    st = {"groups"''', 1)
old = '''                a_, b_ = by_id[cid]["a"], by_id[cid]["b"]
                if not (_pad_on_layer(ck, a_, layer) and _pad_on_layer(ck, b_, layer)):
                    alt = "B.Cu" if layer == "F.Cu" else "F.Cu"
                    if _pad_on_layer(ck, a_, alt) and _pad_on_layer(ck, b_, alt):
                        layer = alt
                        st["layer_swapped"] = st.get("layer_swapped", 0) + 1
                full = _pad_to_pad(ck, poly, layer, net, a_, b_)
                if full is None:
                    st["dropped_stub"] = st.get("dropped_stub", 0) + 1
                    continue
                poly = full
                ex = (poly[0], poly[-1])
            v = ck.violations(poly, layer, net, exempt=ex)
            if v:
                st["dropped_clear"] += 1
                continue
            ck.keep_lane(poly, layer, net)
            lanes.append({"net": net, "layer": layer, "poly": poly, "width": d.get("netcls", {}).get(net, (d["width"],))[0], "conn": cid})
            st["drawn"] += 1
'''
new = '''                a_, b_ = by_id[cid]["a"], by_id[cid]["b"]
                mk = _mark(ck, d, padvias) if pv_ix is not None else None
                if pv_ix is not None:  # E103: a pad off the lane's layer gets a via beside it, lane runs via to via
                    alt = "B.Cu" if layer == "F.Cu" else "F.Cu"
                    ends = [a_, b_]
                    for i, (P, T) in enumerate(((a_, poly[0]), (b_, poly[-1]))):
                        if _pad_on_layer(ck, P, layer) or not _pad_on_layer(ck, P, alt):
                            continue
                        q = _pad_via(ck, pv_ix, d, net, P, alt, T, pv_why)
                        if q is None:
                            ends = None
                            break
                        h = d["via"][0] / 2
                        rect = ((q[0] - h, q[1] - h, q[0] + h, q[1] + h), ())
                        ck.pads.append(rect)
                        d["padvia_rects"].append(rect)
                        ck.vias.append((q, net))
                        ck.keep_lane([P, q], alt, net)
                        padvias.append({"via": q, "pad": P, "net": net, "conn": cid, "layer": alt})
                        ends[i] = q
                    if ends is None:
                        _undo(ck, d, padvias, mk)
                        st["dropped_padvia"] = st.get("dropped_padvia", 0) + 1
                        continue
                    a_, b_ = ends
                elif not (_pad_on_layer(ck, a_, layer) and _pad_on_layer(ck, b_, layer)):
                    alt = "B.Cu" if layer == "F.Cu" else "F.Cu"
                    if _pad_on_layer(ck, a_, alt) and _pad_on_layer(ck, b_, alt):
                        layer = alt
                        st["layer_swapped"] = st.get("layer_swapped", 0) + 1
                full = _pad_to_pad(ck, poly, layer, net, a_, b_)
                if full is None:
                    if mk is not None:
                        _undo(ck, d, padvias, mk)
                    st["dropped_stub"] = st.get("dropped_stub", 0) + 1
                    continue
                poly = full
                ex = (poly[0], poly[-1])
            v = ck.violations(poly, layer, net, exempt=ex)
            if v:
                if pv_ix is not None:
                    _undo(ck, d, padvias, mk)
                st["dropped_clear"] += 1
                continue
            ck.keep_lane(poly, layer, net)
            lanes.append({"net": net, "layer": layer, "poly": poly, "width": d.get("netcls", {}).get(net, (d["width"],))[0], "conn": cid})
            for pv in padvias:
                if pv["conn"] == cid and not pv.get("done"):
                    pv["done"] = True
                    lanes.append({"net": net, "layer": pv["layer"], "poly": [pv["pad"], pv["via"]], "conn": cid,
                                  "width": d.get("netcls", {}).get(net, (d["width"],))[0], "src": "padvia"})
            st["drawn"] += 1
'''
assert old in t
t = t.replace(old, new, 1)
old2 = '''    st["overlaps"] = recount(d, lanes)
    return lanes, st
'''
new2 = '''    st["overlaps"] = recount(d, lanes)
    st["padvias"] = padvias
    st["padvia_refused"] = pv_why
    return lanes, st
'''
assert old2 in t
t = t.replace(old2, new2, 1)
open(p, "w").write(t)

p = "router/bundle_core/model.py"
t = open(p).read()
old = "        super().__init__(d, edge_gap)\n        self.kept = KeptDict()\n"
assert old in t
t = t.replace(old, old + "        if d.get(\"padvia_rects\"):  # E103: pad vias are pads on every layer\n            self.pads = list(d[\"obstacles\"]) + d[\"padvia_rects\"]\n", 1)
open(p, "w").write(t)
