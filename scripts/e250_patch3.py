p='router/core/spine.py'
s=open(p).read()
old='''            bad = check_lanes(D0, dl, x0, y0, nx, ny) if CHECK else []
            rep_att.append(len(bad))'''
new='''            bad = check_lanes(D0, dl, x0, y0, nx, ny) if CHECK else []
            if E250 and legsA and bad and os.environ.get("E250_LEGFILTER") == "1":
                segs_ = [(np.array(l_[m][:2]), np.array(l_[m + 1][:2])) for L_ in (legsA, legsB) for l_ in L_.values() for m in range(len(l_) - 1)]
                def _nearleg(x_, y_):
                    p_ = np.array([x_, y_])
                    for a_, b_ in segs_:
                        ab_ = b_ - a_
                        t_ = min(max(float(np.dot(p_ - a_, ab_)) / (float(np.dot(ab_, ab_)) + 1e-12), 0.0), 1.0)
                        if np.linalg.norm(p_ - (a_ + ab_ * t_)) < 0.2:
                            return True
                    return False
                nb_ = len(bad)
                bad = [k_ for k_ in bad if k_[3] == "self" or not _nearleg(k_[0], k_[1])]
                E250_STATS["legfilter_removed"] = E250_STATS.get("legfilter_removed", 0) + nb_ - len(bad)
            rep_att.append(len(bad))'''
assert old in s
s=s.replace(old,new)
s=s.replace('E248_STATS = {}','E248_STATS = {}\nE250_STATS = {}',1)
s=s.replace('print("E248_STATS", E248_STATS, flush=True)','print("E248_STATS", E248_STATS, E250_STATS, flush=True)')
open(p,'w').write(s)
