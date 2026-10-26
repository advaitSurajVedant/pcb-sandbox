p = "router/fr_keepout/lanes.py"
s = open(p).read()


def rep(a, b):
    global s
    assert a in s, a[:50]
    s = s.replace(a, b, 1)


rep('''def _mark(ck, d, padvias):''', '''E131 = os.environ.get("PCB_E131", "0") == "1"  # E131: the via sits IN the pad (E121 spots), placed before its ribbon


def _pad_via_in(ck, ix, d, net, P, why):
    """E131: an in-pad through via at pad P (E121's candidates and checks). Returns the via point or None."""
    from router.bundle_core import vip
    via = d["via"]
    for kind, V in vip._cands(ck, ix, P, net, via[0]):
        r = vip._via_ok_in_pad(ck, ix, V, net, via, (P,))
        if r:
            why["inpad:" + r] = why.get("inpad:" + r, 0) + 1
            continue
        if any(math.dist(V, v[0]) < via[0] + ck.c for v in ck.vias):
            why["inpad:via"] = why.get("inpad:via", 0) + 1
            continue
        return V
    why["no_spot:inpad"] = why.get("no_spot:inpad", 0) + 1
    return None


def _mark(ck, d, padvias):''')
rep('''                            q = _pad_via(ck, pv_ix, d, net, P, alt, T, pv_why, far)
                            if q is None and STAGGER:''', '''                            if E131:
                                q = _pad_via_in(ck, pv_ix, d, net, P, pv_why)
                            else:
                                q = _pad_via(ck, pv_ix, d, net, P, alt, T, pv_why, far)
                            if q is None and STAGGER and not E131:''')
rep('''                            ck.keep_lane([P, q], alt, net)
                            padvias.append''', '''                            if not E131:
                                ck.keep_lane([P, q], alt, net)
                            padvias.append''')
rep('''                        lanes.append({"net": net, "layer": pv["layer"], "poly": [pv["pad"], pv["via"]], "conn": cid,
                                      "width": d.get("netcls", {}).get(net, (d["width"],))[0], "src": "padvia"})''',
    '''                        if not E131:
                            lanes.append({"net": net, "layer": pv["layer"], "poly": [pv["pad"], pv["via"]], "conn": cid,
                                          "width": d.get("netcls", {}).get(net, (d["width"],))[0], "src": "padvia"})''')
rep('''or os.environ.get("PCB_E130", "0") == "1"


STAGGER = PADVIA and (os.environ.get("PCB_E104_STAGGER", "") == "1" or os.environ.get("PCB_E130", "0") == "1")''',
    '''or os.environ.get("PCB_E130", "0") == "1" or os.environ.get("PCB_E131", "0") == "1"


STAGGER = PADVIA and (os.environ.get("PCB_E104_STAGGER", "") == "1" or os.environ.get("PCB_E130", "0") == "1" or os.environ.get("PCB_E131", "0") == "1")''')
rep('''E130 = os.environ.get("PCB_E130", "0") == "1"  #''', '''E130 = os.environ.get("PCB_E130", "0") == "1" or os.environ.get("PCB_E131", "0") == "1"  #''')
open(p, "w").write(s)
