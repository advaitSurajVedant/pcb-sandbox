import re
p='router/bundle_finish/shift.py'
s=open(p).read()
s=s.replace('STATS = {"jogged": 0, "shrunk": 0, "skipped": 0}','MOVED = set()   # E124: uuids of tracks shifted or created by the shift (dump classifies by it)\nSTATS = {"jogged": 0, "shrunk": 0, "skipped": 0}')
# connector check in dry/real pass (BUNDLE_SHIFT_OWNVIA)
old='''            hits = _via_hits(board, t, na, ne, vias_chk)
            if hits:'''
new='''            if OWNVIA:   # E124: the connectors from a fixed end to the shifted end face the same via test
                for p0, q0, fx in ((a, na, fa), (e, ne, fe)):
                    if fx and _via_hits(board, t, p0, q0, vias_chk):
                        return None
            hits = _via_hits(board, t, na, ne, vias_chk)
            if hits:'''
assert old in s; s=s.replace(old,new)
s=s.replace('def _shift(board, members, d_mm, sign, vias_chk, dry=False):','OWNVIA = os.environ.get("BUNDLE_SHIFT_OWNVIA") == "1"\nONE_WIRE = os.environ.get("BUNDLE_ONE_WIRE") == "1"\n\n\ndef _shift(board, members, d_mm, sign, vias_chk, dry=False):')
# record moved
s=s.replace('''    for t, a, e, a2, e2, fa, fe in plan:
        na = a2 if fa else joint[key(a)]
        ne = e2 if fe else joint[key(e)]
        if t.m_Uuid.AsString() in jogs:''','''    for t, a, e, a2, e2, fa, fe in plan:
        na = a2 if fa else joint[key(a)]
        ne = e2 if fe else joint[key(e)]
        MOVED.add(t.m_Uuid.AsString())
        n0 = len(board.GetTracks())
        if t.m_Uuid.AsString() in jogs:''')
s=s.replace("board.Add(j)","board.Add(j); MOVED.add(j.m_Uuid.AsString())")
s=s.replace("                board.Add(j); MOVED.add(j.m_Uuid.AsString())\n    return len(plan)","                board.Add(j); MOVED.add(j.m_Uuid.AsString())\n    return len(plan)")
s=s.replace("        n0 = len(board.GetTracks())\n","")
open(p,'w').write(s)
p='router/bundle_finish/lay.py'
s=open(p).read()
s=s.replace('''    new = {id(t) for t in made}''','''    from .shift import MOVED
    new = {id(t) for t in made}
    kind = lambda o: "laid" if id(o) in new else ("shifted" if o.m_Uuid.AsString() in MOVED else "static")''')
s=s.replace('laid_by_move=id(t) in new,','laid_by_move=id(t) in new, track_obj=kind(t), via_obj=kind(v),')
open(p,'w').write(s)
