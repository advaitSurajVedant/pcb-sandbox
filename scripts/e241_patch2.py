p = "router/core/spine.py"
s = open(p).read()
a = s.index("                    ta = tb = None\n                    for esc_ in ESC_LIST:")
b = s.index("                    q, w_ = spine_search(D, x0, y0, nx, ny, hw, rowhw, sa, sb, ta[1], tb[1]")
new = '''                    legsA = legsB = None
                    if MODE == "E":
                        ta_ = tb_ = None
                        why_e = "legs blocked"
                        for Le in LE_LIST:
                            for li_a in sl:
                                lA, slA = esc_legs(b, own, extra, ea, [w["nets"][0] for w in ws], ca, pa_dir, oa_, Le, li_a, x0, y0, nx, ny, legcache)
                                if lA is None:
                                    why_e = "A " + str(slA)
                                    continue
                                for li_b in gl:
                                    lB, slB = esc_legs(b, own, extra, eb, [w["nets"][0] for w in ws], cb, tuple(-np.array(pb_dir)), ob2_, Le, li_b, x0, y0, nx, ny, legcache)
                                    if lB is None:
                                        why_e = "B " + str(slB)
                                        continue
                                    ta_, tb_ = (Le + 1.2, [li_a]), (Le + 1.2, [li_b])
                                    legsA, legsB = lA, lB
                                    break
                                if legsA is not None:
                                    break
                            if legsA is not None:
                                break
                        if legsA is None:
                            why = why_e
                            continue
                        ta, tb, esc_used = ta_, tb_, 0.0
                    else:
                        ESC = 1.6
                        La = ESC + max(spread - hw + W / 2, 0.0) + 0.3
                        ta, tb, esc_used = (La, sl), (La, gl), ESC
'''
s = s[:a] + new + s[b:]
s = s.replace("bestlen, pts, why, bd_ = L_, q, w_, (pa_dir, pb_dir, ta[0], tb[0], esc_used)", "bestlen, pts, why, bd_ = L_, q, w_, (pa_dir, pb_dir, ta[0], tb[0], esc_used, legsA, legsB)")
s = s.replace("pa_dir, pb_dir, La_, Lb_, ESC = bd_", "pa_dir, pb_dir, La_, Lb_, ESC, legsA, legsB = bd_")
s = s.replace("        D0, bans, rep_att = D, [], []", "        D0, bans, rep_att = D, [], []\n        legcache = {}")
# lane building
old1 = '''                dl.append([(ea[i][0], ea[i][1], ln[0][2]), (ea[i][0] + pa_dir[0] * ESC, ea[i][1] + pa_dir[1] * ESC, ln[0][2])] + list(ln)
                           + [(eb[i][0] + pb_dir[0] * ESC, eb[i][1] + pb_dir[1] * ESC, ln[-1][2]), (eb[i][0], eb[i][1], ln[-1][2])])'''
new1 = '''                dl.append(_ends(ea[i], eb[i], pa_dir, pb_dir, ESC, ln, legsA, legsB, i))'''
assert old1 in s
s = s.replace(old1, new1)
old2 = '''            pa_ = (ea[i][0], ea[i][1], ln[0][2])
            pb_ = (eb[i][0], eb[i][1], ln[-1][2])
            ea_ = (ea[i][0] + pa_dir[0] * ESC, ea[i][1] + pa_dir[1] * ESC, ln[0][2])
            eb_ = (eb[i][0] + pb_dir[0] * ESC, eb[i][1] + pb_dir[1] * ESC, ln[-1][2])
            w["dpts"] = [list(pa_), list(ea_)] + [list(q) for q in ln] + [list(eb_), list(pb_)]'''
new2 = '''            w["dpts"] = [list(q) for q in _ends(ea[i], eb[i], pa_dir, pb_dir, ESC, ln, legsA, legsB, i)]'''
assert old2 in s
s = s.replace(old2, new2)
helper = '''
def _ends(pa, pb, pa_dir, pb_dir, ESC, ln, legsA, legsB, i):
    """full dpts of one lane: pin A, its lead (straight stub S-mode, routed leg E-mode), the lane, lead, pin B"""
    la, lb = ln[0][2], ln[-1][2]
    if legsA is None:
        return [(pa[0], pa[1], la), (pa[0] + pa_dir[0] * ESC, pa[1] + pa_dir[1] * ESC, la)] + list(ln) + \\
               [(pb[0] + pb_dir[0] * ESC, pb[1] + pb_dir[1] * ESC, lb), (pb[0], pb[1], lb)]
    return [(x, y, la) for x, y in legsA[i]] + list(ln) + [(x, y, lb) for x, y in legsB[i][::-1]]

'''
s = s.replace("\ndef run(inp, planf, out):", helper + "\ndef run(inp, planf, out):")
s = s.replace('    only = os.environ.get("E240_ONLY")', '    global MODE\n    MODE = os.environ.get("E241_MODE", "S")\n    only = os.environ.get("E240_ONLY")')
open(p, "w").write(s)
