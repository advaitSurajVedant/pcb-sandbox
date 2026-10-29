p = 'router/core/guided.py'
s = open(p).read()
s = s.replace("def run(src, planf, dst, repf, lock=False, prm=None, layfn=None, layall=None):",
              "UNLOCK_W, UNLOCK_V = set(), set()   # E216: rescued wires/vias left unlocked (TRUNK arm)\n"
              "MINSEG = 0   # E216: drop segments shorter than the track width (off-grid stubs -> copper slivers)\n\n\n"
              "def run(src, planf, dst, repf, lock=False, prm=None, layfn=None, layall=None):", 1)
s = s.replace("    for net, ly, p0, p1, w in allw:\n        t = pcbnew.PCB_TRACK(c.b)",
              "    if MINSEG:\n        allw = [x for x in allw if math.dist(x[2], x[3]) >= x[4] / MM]\n"
              "    for net, ly, p0, p1, w in allw:\n        t = pcbnew.PCB_TRACK(c.b)", 1)
s = s.replace("        t.SetLocked(bool(lock))\n        c.b.Add(t)",
              "        t.SetLocked(bool(lock) and (net, ly, tuple(p0), tuple(p1)) not in UNLOCK_W)\n        c.b.Add(t)", 1)
s = s.replace("        vv.SetLocked(bool(lock))", "        vv.SetLocked(bool(lock) and (net, tuple(p)) not in UNLOCK_V)", 1)
open(p, 'w').write(s)
p = 'router/core/trunk.py'
s = open(p).read()
s = s.replace('        w0 += w1\n        v0 += v1\n        merge(r0, r1, [i], "single")',
              '        w0 += w1\n        v0 += v1\n'
              '        G.UNLOCK_W.update((x[0], x[1], tuple(x[2]), tuple(x[3])) for x in w1)\n'
              '        G.UNLOCK_V.update((x[0], tuple(x[1])) for x in v1)\n'
              '        merge(r0, r1, [i], "single")', 1)
s = s.replace('    G.SAMENET_VIA = int(prm["sv"])', '    G.SAMENET_VIA = int(prm["sv"])\n    G.MINSEG = int("--minseg" in a)', 1)
open(p, 'w').write(s)
