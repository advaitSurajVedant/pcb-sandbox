p = "router/fr_keepout/lanes.py"
s = open(p).read()


def rep(a, b):
    global s
    assert a in s, a[:40]
    s = s.replace(a, b)


rep('''def _pad_via(ck, ix, d, net, P, ply, toward, why):''', '''STAGGER = PADVIA and os.environ.get("PCB_E104_STAGGER", "") == "1"


def _pad_via(ck, ix, d, net, P, ply, toward, why, far=False):''')
rep('''    cands = []
    for k in range(28):
        r = 0.25 + 0.1 * k
''', '''    cands = []
    vp = via[0] + ck.c  # E104: a far pad's via starts about 2x via pitch out (staggered with its near neighbours)
    r0 = 2.0 * vp if (STAGGER and far) else 0.25
    for k in range(34):
        r = r0 + 0.1 * k
        if STAGGER and r > 6.0:
            break
''')
rep('''                    ends = [a_, b_]
                    for i,''', '''                    ends = [a_, b_]
                    far = bool(STAGGER and (st["drawn"] % 2))
                    for i,''')
rep("q = _pad_via(ck, pv_ix, d, net, P, alt, T, pv_why)",
    "q = _pad_via(ck, pv_ix, d, net, P, alt, T, pv_why, far)\n                        if q is None and STAGGER:\n                            q = _pad_via(ck, pv_ix, d, net, P, alt, T, pv_why, not far)")
rep('''                    if ends is None:
                        _undo(ck, d, padvias, mk)
                        st["dropped_padvia"] = st.get("dropped_padvia", 0) + 1
                        continue
                    a_, b_ = ends''', '''                    if ends is None:
                        _undo(ck, d, padvias, mk)
                        if STAGGER and _pad_on_layer(ck, a_, alt) and _pad_on_layer(ck, b_, alt):
                            layer = alt  # E104: no via fits: keep the lane on the pads' own layer
                            st["padvia_kept_on_pad_layer"] = st.get("padvia_kept_on_pad_layer", 0) + 1
                            ends = [a_, b_]
                        else:
                            st["dropped_padvia"] = st.get("dropped_padvia", 0) + 1
                            continue
                    a_, b_ = ends''')
open(p, "w").write(s)
d = open("scripts/e103_dry.py").read().replace("e103", "e104").replace("E103", "E104")
d = d.replace('PCB_E104_PADVIA="1")', 'PCB_E103_PADVIA="1", PCB_E104_STAGGER="1")')
d = d.replace('padvia|E100 oracle', 'padvia|kept_on_pad|E100 oracle')
open("scripts/e104_dry.py", "w").write(d)
