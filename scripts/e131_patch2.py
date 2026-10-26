p = "router/fr_keepout/lanes.py"
s = open(p).read()


def rep(a, b):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b, 1)


rep('''    st = {"groups": len(placed), "drawn": 0, "dropped_bounds": 0, "dropped_clear": 0, "short": 0}
    for p in placed:
        g = gs[p["group"]]''', '''    st = {"groups": len(placed), "drawn": 0, "dropped_bounds": 0, "dropped_clear": 0, "short": 0}
    pre131 = {}
    if E131 and pv_ix is not None:  # E131: every F.Cu-only bus pad's in-pad via first, obstacle for every ribbon
        h_ = d["via"][0] / 2
        for p in placed:
            for cid in gs[p["group"]]["conns"]:
                for i, P in enumerate((by_id[cid]["a"], by_id[cid]["b"])):
                    if _pad_on_layer(ck, P, "B.Cu") or not _pad_on_layer(ck, P, "F.Cu"):
                        continue
                    q = _pad_via_in(ck, pv_ix, d, by_id[cid]["net"], P, pv_why)
                    if q is None:
                        continue
                    rect = ((q[0] - h_, q[1] - h_, q[0] + h_, q[1] + h_), ())
                    ck.pads.append(rect)
                    ck.vias.append((q, by_id[cid]["net"]))
                    pre131[(cid, i)] = (q, rect)
        st["e131_pre"] = len(pre131)
    for p in placed:
        g = gs[p["group"]]''')
rep('''                        for i, (P, T) in enumerate(((a_, poly[0]), (b_, poly[-1]))):
                            if _pad_on_layer(ck, P, layer) or not _pad_on_layer(ck, P, alt):
                                continue
                            if E131:''', '''                        for i, (P, T) in enumerate(((a_, poly[0]), (b_, poly[-1]))):
                            if E131:
                                if layer == "F.Cu":
                                    continue
                                if (cid, i) not in pre131:
                                    if _pad_on_layer(ck, P, "B.Cu"):
                                        continue
                                    ends = None
                                    break
                                q, rect = pre131[(cid, i)]
                                padvias.append({"via": q, "pad": P, "net": net, "conn": cid, "layer": alt})
                                ends[i] = q
                                continue
                            if _pad_on_layer(ck, P, layer) or not _pad_on_layer(ck, P, alt):
                                continue
                            if E131:''')
rep('''    st["padvias"] = padvias''', '''    if E131:
        used = {tuple(pv["via"]) for pv in padvias}
        d["padvia_rects"] = [r_ for (q_, r_) in pre131.values() if tuple(q_) in used]
        st["e131_used"] = len(used)
    st["padvias"] = padvias''')
open(p, "w").write(s)
