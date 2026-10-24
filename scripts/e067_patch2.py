import re
p = "router/bundle_finish/shift.py"
s = open(p).read()
s = s.replace("import math\n", "import math\nimport os\n", 1)
s = s.replace('''    outside = set()
    for t in board.GetTracks():
        if t.m_Uuid.AsString() in ids:
            continue
        for p in ((t.GetPosition(),) if t.GetClass() == "PCB_VIA" else (t.GetStart(), t.GetEnd())):
            outside.add(key(p))
    for fp in board.GetFootprints():
        for pd in fp.Pads():
            outside.add(key(pd.GetPosition()))
''', '''    carry = os.environ.get("BUNDLE_VIAS") == "1"   # E067 step 3: vias and short wires travel with the bundle
    vias = {key(t.GetPosition()): t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"} if carry else {}
    padk = set(key(pd.GetPosition()) for fp in board.GetFootprints() for pd in fp.Pads())
    outside = set()
    for t in board.GetTracks():
        if t.m_Uuid.AsString() in ids:
            continue
        for p in ((t.GetPosition(),) if t.GetClass() == "PCB_VIA" else (t.GetStart(), t.GetEnd())):
            if key(p) in vias and key(p) not in padk:
                continue   # a via (and the wires on its other layer) moves with the bundle
            outside.add(key(p))
    outside |= padk
''', 1)
s = s.replace('''        if L < 3 * d_mm * MM:
            continue
''', '''        fixed_a, fixed_e = key(a) in outside or len(ends[key(a)]) < 2, key(e) in outside or len(ends[key(e)]) < 2
        if L < 3 * d_mm * MM and not (carry and not fixed_a and not fixed_e and L > 0):
            continue
''', 1)
s = s.replace('''    for t, a, e, a2, e2, fa, fe in plan:
        na = a2''', '''    if carry:
        moved_to = {}
        for k0, q in joint.items():
            if k0 in vias:
                moved_to[k0] = q
        for t0 in board.GetTracks():
            if t0.m_Uuid.AsString() in ids:
                continue
            if t0.GetClass() == "PCB_VIA":
                if key(t0.GetPosition()) in moved_to:
                    t0.SetPosition(moved_to[key(t0.GetPosition())])
            else:
                if key(t0.GetStart()) in moved_to:
                    t0.SetStart(moved_to[key(t0.GetStart())])
                if key(t0.GetEnd()) in moved_to:
                    t0.SetEnd(moved_to[key(t0.GetEnd())])
    for t, a, e, a2, e2, fa, fe in plan:
        na = a2''', 1)
open(p, "w").write(s)
