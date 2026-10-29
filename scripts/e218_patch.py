"""E218 arm R: add narrow() to router/core/trunk.py (flag --r 1). One-off patcher."""
p = "router/core/trunk.py"
s = open(p).read()
if "def narrow(" in s:
    raise SystemExit("already patched")
old = '''    if prm.get("c1") and prm.get("astar", 1) and "astar" not in rep and len(plan_pts) >= 2:'''
new = '''    if prm.get("r") and prm.get("astar", 1) and "astar" not in rep and n > 1 and prm.get("_defer") is None:
        return narrow(c, ob, bd, plan_pts, accepted, acc, vias_all, grid, prm)
    if (prm.get("c1") or prm.get("r")) and prm.get("astar", 1) and "astar" not in rep and len(plan_pts) >= 2:'''
assert old in s
s = s.replace(old, new)
helper = '''def narrow(c, ob, bd, plan_pts, accepted, acc, vias_all, grid, prm):
    """E218 arm R: no pad-free path for the whole ribbon: lay the widest run of neighbouring wires that has one (a narrower
    ribbon), then the wires on each side the same way. Wires with no path at all are lost (left to the wire-by-wire stage)."""
    n = bd["wires"]
    P0 = R.Poly(plan_pts)
    order = sorted(range(n), key=lambda i: P0.lateral(*bd["ends_a"][i]))
    w0 = max(c.width_of(nm) for nm in bd["nets"]) / MM
    minp0 = w0 + c.clr / MM + 0.02
    pit0 = [x for x in (bd.get("pitch_a"), bd.get("pitch_b")) if x]
    lp0 = min(max(min(pit0) if pit0 else minp0, minp0), 3 * minp0)
    if FIELD[0] is None:
        FIELD[0] = RP.Field(c, MM)
    ea, eb = bd["ends_a"], bd["ends_b"]
    ca = (sum(e[0] for e in ea) / n, sum(e[1] for e in ea) / n)
    cb = (sum(e[0] for e in eb) / n, sum(e[1] for e in eb) / n)
    raw = R.build_poly(bd, ca, cb, grid)
    ea_dir, eb_dir = R.row_dir(raw, ea), R.row_dir(raw[::-1], eb)
    lays = dict.fromkeys([bd["plan"]["stretches"][0]["layer"], "F.Cu", "B.Cu"])

    def fits(idx):
        k = len(idx)
        ea_, eb_ = [ea[i] for i in idx], [eb[i] for i in idx]
        ca_ = (sum(e[0] for e in ea_) / k, sum(e[1] for e in ea_) / k)
        cb_ = (sum(e[0] for e in eb_) / k, sum(e[1] for e in eb_) / k)
        rad = ((k - 1) * lp0 + w0) / 2 + 0.05
        ska, skb = R.skips(ea_, ca_, ea_dir), R.skips(eb_, cb_, eb_dir)
        ra, rb = R.ESC + R.fan_spread(ea_, ca_, ea_dir, lp0) + 0.5, R.ESC + R.fan_spread(eb_, cb_, eb_dir, lp0) + 0.5
        for lay_try in lays:
            if RP.find(FIELD[0], lay_try, rad, set(bd["nets"][i] for i in idx), ca_, ea_dir, cb_, eb_dir, c.clr / MM,
                       c.edge_clr / MM, ra, rb, ra + 3.0, rb + 3.0, skip_a=ska, skip_b=skb):
                return True
        return False

    def combine(parts):
        W, V = [], []
        rep = dict(laid=0, vias=0, len_mm=0.0, trunk_mm=0.0, ends_mm=0.0, fails=[], lost=[], parts=[])
        for w_, v_, r_ in parts:
            W += w_
            V += v_
            for key in ("laid", "vias"):
                rep[key] += r_.get(key, 0)
            for key in ("len_mm", "trunk_mm", "ends_mm"):
                rep[key] = round(rep[key] + r_.get(key, 0.0), 1)
            ix = r_.get("_idx")
            if ix is not None:
                rep["fails"] += [[ix[f[0]]] + list(f[1:]) for f in r_.get("fails", [])]
                rep["lost"] += [ix[j] for j in r_.get("lost", [])]
                rep["parts"].append(len(ix))
            else:
                rep["fails"] += r_.get("fails", [])
                rep["lost"] += r_.get("lost", [])
                rep["parts"] += r_.get("parts", [])
        return W, V, rep

    def lay(idx):
        """idx: positions in `order`; lay them as the widest ribbons that fit"""
        if not idx:
            return [], [], {}
        wi = [order[j] for j in idx]
        if len(wi) == 1:
            w_, v_, r_ = lay_bundle(c, ob, sub_bundle(bd, wi), accepted, acc, vias_all, grid, prm)
            return combine([(w_, v_, dict(r_, _idx=wi))])
        for k in range(len(idx), 1, -1):
            for s_ in range(len(idx) - k + 1):
                if fits(wi[s_:s_ + k]):
                    w_, v_, r_ = lay_bundle(c, ob, sub_bundle(bd, wi[s_:s_ + k]), accepted, acc, vias_all, grid, prm)
                    out = [(w_, v_, dict(r_, _idx=wi[s_:s_ + k]))]
                    for part in (idx[:s_], idx[s_ + k:]):
                        if part:
                            out.append(lay(part))
                    return combine(out)
        return combine([lay([j]) for j in idx])

    W, V, rep = lay(list(range(n)))
    rep.update(nets=bd["nets"], wires=n, narrowed=1, lost=sorted(set(rep["lost"])))
    rep["why"] = "narrowed %s" % rep["parts"]
    return W, V, rep


def sub_bundle(bd, idx):'''
s = s.replace("def sub_bundle(bd, idx):", helper, 1)
s = s.replace("c1=0.0, c2=0.0, sv=0.0", "c1=0.0, c2=0.0, r=0.0, sv=0.0", 1)
s = s.replace('"--sv", "--fk"', '"--sv", "--r", "--fk"', 1)
open(p, "w").write(s)
print("ok")
