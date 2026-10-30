p="router/core/spine.py"
s=open(p).read()
s=s.replace("        if MODE == 'E':\n            cand_a","        if MODE in ('E', 'DE'):\n            cand_a",1)
s=s.replace('                    if MODE == "E":\n                        nets_','                    if MODE in ("E", "DE"):\n                        nets_',1)
old="                            for Le in LE_LIST:\n                                for sh in SHIFTS:\n"
new="""                            if MODE == "DE":
                                got = de_legs(ws, nm_, es_, c_, o_, ord_, lays_)
                                res_[nm_] = legres[ck_] = got
                                continue
"""
assert s.count(old)==1
s=s.replace(old,new+old,1)
fn='''
DE_LE = (4.0, 5.0, 6.5, 8.0, 10.0)


def de_legs(ws, nm, es, c, o, order, lays):
    """E241 arm DE (control): legs = the designer's own copper from each pin up to the slot line Le beyond c, one layer, no via.
    -> (legs {i: pts}, Le, shift, layer) or None"""
    o = np.array(o, float)
    nrm = np.array([-o[1], o[0]])
    for Le in DE_LE:
        legs, cross, lay = {}, {}, set()
        for i, w in enumerate(ws):
            d = w.get("dpts")
            if not d:
                break
            pts = list(d) if nm == "A" else list(d)[::-1]
            leg = []
            for k, p in enumerate(pts):
                leg.append(p)
                if np.dot(np.array(p[:2]) - np.array(c), o) >= Le:
                    break
            else:
                break
            if len({int(p[2]) for p in leg}) != 1 or int(leg[0][2]) not in lays:
                break
            lay.add(int(leg[0][2]))
            q0, q1 = np.array(leg[-2][:2]), np.array(leg[-1][:2])
            t_ = (Le - np.dot(q0 - np.array(c), o)) / max(np.dot(q1 - q0, o), 1e-9)
            qx = q0 + (q1 - q0) * min(max(t_, 0.0), 1.0)
            leg[-1] = (float(qx[0]), float(qx[1]), leg[-1][2])
            legs[i] = [(float(p[0]), float(p[1])) for p in leg]
            cross[i] = float(np.dot(qx - np.array(c), nrm))
        else:
            if len(lay) == 1:
                n = len(es)
                sh = sum(cross.values()) / n
                return (legs, Le, sh, lay.pop())
    return None

'''
s=s.replace("\ndef _ends(", fn+"\ndef _ends(",1)
open(p,"w").write(s)
