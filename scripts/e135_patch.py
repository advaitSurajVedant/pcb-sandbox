p = "router/fr_keepout/lanes.py"
s = open(p).read()
old = """                    full = _pad_to_pad(ck, poly, layer, net, a_, b_, free=E133)
                    if full is None:
                        if mk is not None:
                            _undo(ck, d, padvias, mk)
                        st["dropped_stub"] = st.get("dropped_stub", 0) + 1
                        continue
                    poly = full
                    ex = (poly[0], poly[-1])
                v = ck.violations(poly, layer, net, exempt=ex)
"""
new = """                    full = _pad_to_pad(ck, poly, layer, net, a_, b_, free=E133)
                    if E135:  # E135: slide the ribbon across the pad row, one pitch at a time, to the nearest clear offset
                        x0_, y0_, x1_, y1_ = ck.bbox
                        cap = max(1, int(min(x1_ - x0_, y1_ - y0_) / pitch / 4))
                        cands = [0] + [s_ * j for j in range(1, cap + 1) for s_ in (1, -1)]
                        okp = None
                        for sh in cands:
                            ps = poly if sh == 0 else merge_collinear(offset_poly(pts, o + sh * pitch))
                            if len(ps) < 2:
                                continue
                            fs = full if sh == 0 else _pad_to_pad(ck, ps, layer, net, a_, b_, free=E133)
                            if fs is None:
                                continue
                            if not ck.violations(fs, layer, net, exempt=(fs[0], fs[-1])):
                                okp = (sh, fs)
                                break
                        if okp is not None:
                            full = okp[1]
                            if okp[0]:
                                st["e135_shifted"] = st.get("e135_shifted", 0) + 1
                    if full is None:
                        if mk is not None:
                            _undo(ck, d, padvias, mk)
                        st["dropped_stub"] = st.get("dropped_stub", 0) + 1
                        continue
                    poly = full
                    ex = (poly[0], poly[-1])
                v = ck.violations(poly, layer, net, exempt=ex)
"""
assert old in s
s = s.replace(old, new)
s = s.replace('E130 = os.environ.get("PCB_E130"',
              'E135 = os.environ.get("PCB_E135", "0") == "1"  # E135: ribbon centre line slid beside the pad row to a clear offset\nE130 = os.environ.get("PCB_E130"', 1)
open(p, "w").write(s)
