p = 'router/fr_keepout/lane_ribbon_lay.py'
s = open(p).read()
s = s.replace('DBG = []\n', 'DBG = []\nCUR_OWN = []   # E318: net codes of the polys being validated (per lane), [] = old behaviour\n', 1)
old = '''        allp = np.vstack(S)
        m_ = w / 2 + clr - 0.03
        for pd in allpads:
            if not pd.IsOnLayer(layer) or pd.GetNetCode() in skip:
                continue
'''
new = '''        allp = np.vstack(S)
        m_ = w / 2 + clr - 0.03
        if SHORT and len(CUR_OWN) == len(S) and len(S) > 1:
            for pd in allpads:
                if not pd.IsOnLayer(layer):
                    continue
                bb = pd.GetBoundingBox()
                l_, r_, t_, b2 = tomm(bb.GetLeft()) - m_, tomm(bb.GetRight()) + m_, tomm(bb.GetTop()) - m_, tomm(bb.GetBottom()) + m_
                for k_, Sk in enumerate(S):
                    if pd.GetNetCode() == CUR_OWN[k_]:
                        continue
                    if ((Sk[:, 0] > l_) & (Sk[:, 0] < r_) & (Sk[:, 1] > t_) & (Sk[:, 1] < b2)).any():
                        DBG.append('pad2 ' + pd.GetParentFootprint().GetReference() + pd.GetNumber()); return False
            return True
        for pd in allpads:
            if not pd.IsOnLayer(layer) or pd.GetNetCode() in skip:
                continue
'''
assert old in s
s = s.replace(old, new, 1)
old = '                    polys = [offset_pts(P_, (k - (n - 1) / 2) * pe) for k in range(n)]\n'
assert old in s
s = s.replace(old, old + '                    CUR_OWN[:] = [u[2].GetNetCode() for u in uw2]\n', 1)
# row_split calls valid_fn with first / second: own order = uw order after assignment (uw2)
s = s.replace('''        if direct:
            dpa =''', '''        if direct:
            CUR_OWN[:] = []
            dpa =''', 1) if '        if direct:\n            dpa =' in s else s
s = s.replace('            dp = [[tuple(u[0])', '            dp = [[tuple(u[0])')  # no-op
# edge: ignore the first and last 1.5 mm of a candidate
s = s.replace('''        for x, y in _dense(pl):
            i, j = ridx(x, y)''', '''        D_ = _dense(pl)
        for x, y in D_:
            if min(math.hypot(x - pl[0][0], y - pl[0][1]), math.hypot(x - pl[-1][0], y - pl[-1][1])) < 1.5:
                continue
            i, j = ridx(x, y)''', 1)
open(p, 'w').write(s)
