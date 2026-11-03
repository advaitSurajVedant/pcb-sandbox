p='router/fr_keepout/chain_trunk.py'
s=open(p).read()
a=s.index("                if os.environ.get('DUMP'):")
b=s.index("                for c in confl.values():\n                    if c.any():")
new="""                if os.environ.get('DUMP'):
                    pairs = collections.Counter(); zone = collections.Counter(); cells = []
                    pxy = {n_: np.array([[tomm(q.GetPosition().x), tomm(q.GetPosition().y)] for q in nets[n_].values()]) for n_ in nets_ord}
                    allxy = np.array([[tomm(q.GetPosition().x), tomm(q.GetPosition().y)] for q in allp])
                    for n_, c in confl.items():
                        for (i_, j_) in np.argwhere(c):
                            oth = [m_ for m_ in nets_ord if m_ != n_ and infl[m_][i_, j_]]
                            for m_ in oth:
                                if n_ < m_: pairs[(n_, m_)] += 1
                            x_, y_ = ctr(i_, j_)
                            inv = [n_] + oth
                            dmin = min(np.hypot(*(pxy[k_] - [x_, y_]).T).min() for k_ in inv)
                            ndist = np.hypot(*(allxy - [x_, y_]).T)
                            z_ = 'pin_escape' if dmin <= 1.0 else ('pad_gap' if (ndist <= 1.9).sum() >= 2 else 'open_field')
                            zone[z_] += 1; cells.append((x_, y_, z_))
                    LASTDUMP[(ck, lname)] = dict(pass_=ps, shared=nconf, zone=dict(zone), pairs=[(int(a_), int(b_), v) for (a_, b_), v in pairs.most_common(10)], cells=cells)
"""
s=s[:a]+new+s[b:]
s=s.replace("    out[\"totals\"] = dict(tot)\n","    out[\"totals\"] = dict(tot)\n    if LASTDUMP:\n        json.dump({'%s|%s' % k: v for k, v in LASTDUMP.items()}, open(os.environ['DUMP'], 'w'))\n")
open(p,'w').write(s)
