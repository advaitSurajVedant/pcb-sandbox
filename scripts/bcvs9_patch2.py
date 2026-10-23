f = "router/bundle_core/stubs.py"
s = open(f).read()
s = s.replace('''    for e in ck.edges:
        if seg_seg(p, p, (e[0], e[1]), (e[2], e[3])) < g:
            return False
    for ly in ("F.Cu", "B.Cu"):
        for c, e, onet in ck.kept.get(ly, ()):
            need = dia / 2 + ck.w / 2 + ck.c if onet != net else dia / 2 + ck.w / 2
            if seg_seg(p, p, c, e) < need - 1e-6:
                return False
''', '''    px, py = p
    for e in ck.edges:
        if pt_seg_lt(px, py, e[0], e[1], e[2], e[3], g):
            return False
    for ly in ("F.Cu", "B.Cu"):
        for c, e, onet in ck.kept.get(ly, ()):
            need = dia / 2 + ck.w / 2 + ck.c if onet != net else dia / 2 + ck.w / 2
            if pt_seg_lt(px, py, c[0], c[1], e[0], e[1], need - 1e-6):
                return False
''')
open(f, "w").write(s)
