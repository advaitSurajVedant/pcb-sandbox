"""E474 s4: per-wire A* + hug 0.5 with mid-route vias (max 2). A = designer fans fixed; B = E472 row b fans fixed. usage: e474_s4.py A|B. No router change, no job."""
import os, sys
ROW = sys.argv[1]; os.environ["E474_ROW3"] = "2"
os.environ["E472_PADM"] = "box"; os.environ.setdefault("E472_ROW", "b"); os.environ["E472_DIAG"] = "1"
src = open("scripts/e472_s2.py").read()
a_ = src.index("pieces, vias, report = [], [], []\nt_all")
b_ = src.index("# ------- joint fans")
INJ = open("scripts/e473_inject.py").read()
CUT = open("scripts/e474_cut.py").read()
INJ = INJ.replace("FANINFO = []", CUT + "\nFANINFO = []", 1)
old = '_SRCFILE = DES if SRC_ == "designer" else "runs/builder/e472/s2_b/lay.kicad_pcb"'
assert old in INJ
INJ = INJ.replace(old, '_SRCFILE = DES if K_ == "designer" else "runs/builder/e472/s2_b/lay.kicad_pcb"')
DRV = 'K_ = %r\nexec(INJ_, globals())\n' % ("designer" if ROW == "A" else "rowb")
L = open("scripts/e474_s3_lanes.py").read()


def rep(o, n):
    global L
    assert o in L, o
    L = L.replace(o, n, 1)


rep("    if not hop:\n        lab, _", "    if False:\n        lab, _")
rep("        if st == goal:", "        if st[0] == lb and st[2] == dst[0] and st[3] == dst[1] and st[1] % 2 == (1 if hop else 0):")
rep("if hop and u == 0 and viaok[r, c] and fr[BL if l == FL else FL][r, c] and l == la:", "if u < 2 and viaok[r, c] and fr[BL if l == FL else FL][r, c]:")
rep("ns = (nl, 1, r, c)", "ns = (nl, u + 1, r, c)")
i0 = L.index("    if hop:\n        iv = next")
i1 = L.index('    return segs, "ok"')
NEW = '''    ch = [k for k in range(len(cp) - 1) if cp[k][0] != cp[k + 1][0]]
    cuts = [0] + [k + 1 for k in ch] + [len(cp)]
    lays = [cp[0][0]] + [cp[k + 1][0] for k in ch]
    parts = []; segs = []
    for j, l_ in enumerate(lays):
        sub = pts[cuts[j]:cuts[j + 1]] if j == len(lays) - 1 else pts[cuts[j]:cuts[j + 1] + 1]
        sub = dedupe(simp_checked(sub, fm[l_])); parts.append((l_, sub)); segs += [(a, b, l_) for a, b in zip(sub, sub[1:])]
    commit3(net, parts, [pts[k] for k in ch]); VIAS4.append(len(ch))
'''
L = L[:i0] + NEW + L[i1:]
L = "VIAS4 = []\n" + L
rep('runs/builder/e474/s3/row%d_laid.json" % ROW3', 'runs/builder/e474/s4/row' + ROW + '_laid.json"')
L += "\njson.dump(dict(vias_added=sum(VIAS4)), open('runs/builder/e474/s4/row%s_extra.json', 'w'))\n" % ROW
src = src[:a_] + "INJ_ = %r\n" % INJ + DRV + "\n" + L + "\n" + src[b_:]
src = src.replace('"runs/builder/e472/s2_%s/" % ROW', '"runs/builder/e474/s4/row%s/"' % ROW)
src = src.replace('exec(open("scripts/_e472_diag.py").read(), globals())', 'pass')
src = src.replace("exec(TAIL, globals())", open("scripts/e474_padtrue.py").read() + "\nexec(TAIL, globals())", 1)
os.makedirs("runs/builder/e474/s4/row" + ROW, exist_ok=True)
exec(compile(src, "e474s4_patched", "exec"), {"__name__": "__main__"})
