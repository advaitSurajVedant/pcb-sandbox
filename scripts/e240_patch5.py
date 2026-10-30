p = "router/core/spine.py"
s = open(p).read()
old_start = s.index("                    ta = tb = None\n")
old_end = s.index("                    sa = (ca[0] + pa_dir[0] * ta[0]")
new = '''                    global ESC
                    ta = tb = None
                    for esc_ in ESC_LIST:
                        ESC = esc_
                        ta = tb = None
                        for fx in TAPER_F:
                            La = ESC + max(spread - hw + W / 2, 0.0) * fx + 0.3
                            r_ = taper_layers(D, ca, ea, np.array(pa_dir), La, oa_, x0, y0, nx, ny)
                            if set(r_).intersection(sl):
                                ta = (La, [li for li in r_ if li in sl])
                                break
                        for fx in TAPER_F:
                            Lb = ESC + max(spread - hw + W / 2, 0.0) * fx + 0.3
                            r_ = taper_layers(D, cb, eb, np.array(pb_dir), Lb, ob2_[::-1], x0, y0, nx, ny)
                            if set(r_).intersection(gl):
                                tb = (Lb, [li for li in r_ if li in gl])
                                break
                        if ta is not None and tb is not None:
                            break
                    if ta is None or tb is None:
                        why = "taper blocked"
                        continue
                    esc_used = ESC
'''
s = s[:old_start] + new + s[old_end:]
s = s.replace("bd_ = L_, q, w_, (pa_dir, pb_dir, ta[0], tb[0])", "bd_ = L_, q, w_, (pa_dir, pb_dir, ta[0], tb[0], esc_used)")
s = s.replace("pa_dir, pb_dir, La_, Lb_ = bd_", "pa_dir, pb_dir, La_, Lb_, ESC = bd_")
s = s.replace("TAPER_F = (", "ESC_LIST = (1.6, 2.6, 3.6, 4.6, 5.6, 7.0)   # straight-out lengths tried (clear a pad row before the taper)\nTAPER_F = (", 1)
open(p, "w").write(s)
