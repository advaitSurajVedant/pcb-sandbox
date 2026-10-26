"""one-off: apply the PCB_E133 edit to router/fr_keepout/lanes.py (idempotent)."""
p = "router/fr_keepout/lanes.py"
s = open(p).read()
if "E133" in s:
    raise SystemExit("already patched")


def rep(a, b):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b, 1)


rep('PADVIA = (os.environ.get("PCB_E103_PADVIA", "") == "1"',
    'E133 = os.environ.get("PCB_E133", "0") == "1"  # E133 (diagnose): bus pads start from the designer\'s own escape (PCB_E133_DES)\n'
    'PADVIA = os.environ.get("PCB_E133", "0") == "1" or (os.environ.get("PCB_E103_PADVIA", "") == "1"')
rep('    if E131 and pv_ix is not None:  # E131: every', '''    pre133, c133 = {}, {"given": 0, "none": 0, "via": 0}
    if E133 and pv_ix is not None:
        import sys
        sys.path.insert(0, "scripts")
        import e133_stubs as _e133
        des = os.environ["PCB_E133_DES"]
        allp = [q for p in placed for cid in gs[p["group"]]["conns"] for q in (by_id[cid]["a"], by_id[cid]["b"])]
        for p in placed:
            for cid in gs[p["group"]]["conns"]:
                for i, P in enumerate((by_id[cid]["a"], by_id[cid]["b"])):
                    o = min((q for q in allp if math.dist(q, P) > 1e-6), key=lambda q: math.dist(q, P), default=None)
                    if o is None:
                        continue
                    n_ = math.dist(o, P)
                    e = _e133.escape(des, by_id[cid]["net"], P, ((o[0] - P[0]) / n_, (o[1] - P[1]) / n_))
                    if e is None:
                        c133["none"] += 1
                        continue
                    c133["given"] += 1
                    if e["via"] is not None:
                        c133["via"] += 1
                        h_ = d["via"][0] / 2
                        q = e["via"]
                        rect = ((q[0] - h_, q[1] - h_, q[0] + h_, q[1] + h_), ())
                        ck.pads.append(rect)
                        ck.vias.append((q, by_id[cid]["net"]))
                        e["rect"] = rect
                    if len(e["poly"]) > 1:
                        ck.keep_lane(e["poly"], e["layer"], by_id[cid]["net"])
                    e["end"] = e["via"] if e["via"] is not None else e["poly"][-1]
                    pre133[(cid, i)] = e
        st["e133"] = c133
    if E131 and pv_ix is not None:  # E131: every''')
rep('''for i, P in enumerate((by_id[cid]["a"], by_id[cid]["b"])):
                    if _pad_on_layer(ck, P, "B.Cu") or''', '''for i, P in enumerate((by_id[cid]["a"], by_id[cid]["b"])):
                    if (cid, i) in pre133 or _pad_on_layer(ck, P, "B.Cu") or''')
rep('''                            if E131:
                                if layer == "F.Cu":
                                    continue''', '''                            if E133 and (cid, i) in pre133:
                                e = pre133[(cid, i)]
                                if e["via"] is None and e["layer"] != layer:
                                    ends = None
                                    st["e133_layer_mismatch"] = st.get("e133_layer_mismatch", 0) + 1
                                    break
                                if e["via"] is not None:
                                    padvias.append({"via": e["via"], "pad": P, "net": net, "conn": cid, "layer": alt, "e133": e})
                                else:
                                    padvias.append({"pad": P, "net": net, "conn": cid, "e133": e})
                                ends[i] = e["end"]
                                continue
                            if E131:
                                if layer == "F.Cu":
                                    continue''')
rep("full = _pad_to_pad(ck, poly, layer, net, a_, b_)", "full = _pad_to_pad(ck, poly, layer, net, a_, b_, free=E133)")
rep("def _pad_to_pad(ck, poly, layer, net, a, b):", "def _pad_to_pad(ck, poly, layer, net, a, b, free=False):")
rep("    if not (_pad_on_layer(ck, a, layer) and _pad_on_layer(ck, b, layer)):\n        return None\n\n    def dist",
    "    if not free and not (_pad_on_layer(ck, a, layer) and _pad_on_layer(ck, b, layer)):\n        return None\n\n    def dist")
rep('''                        pv["done"] = True
''', '''                        pv["done"] = True
                        if pv.get("e133") and len(pv["e133"]["poly"]) > 1:
                            lanes.append({"net": net, "layer": pv["e133"]["layer"], "poly": pv["e133"]["poly"], "conn": cid,
                                          "width": d.get("netcls", {}).get(net, (d["width"],))[0], "src": "padstub"})
''')
rep('''        used = {tuple(pv["via"]) for pv in padvias}
        d["padvia_rects"] = [r_ for (q_, r_) in pre131.values() if tuple(q_) in used]''', '''        used = {tuple(pv["via"]) for pv in padvias if pv.get("via")}
        d["padvia_rects"] = [r_ for (q_, r_) in pre131.values() if tuple(q_) in used]
        d["padvia_rects"] += [e_["rect"] for e_ in pre133.values() if e_.get("rect") and tuple(e_["via"]) in used]
        padvias[:] = [pv for pv in padvias if pv.get("via")]''')
open(p, "w").write(s)
print("ok")
