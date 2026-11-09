p = 'scripts/e483_s1b.py'; s = open(p).read()
a = s.index("    for m in KK:\n        if m == n: continue\n        for j in range(1, len(net_v[m])):\n            if LAY[m][j-1] != l")
b = s.index("    for x, y, m in VIAS:\n        if m != n and psd((x, y), a, c)")
new = """    for m, j in (NEAR if NEAR is not None else [(m, j) for m in KK if m != n for j in range(1, len(net_v[m]))]):
        if m == n or LAY[m][j-1] != l: continue
        if ss(a, c, tuple(net_v[m][j-1][:2]), tuple(net_v[m][j][:2]))-(w+W[m])/2 < CS: return True
"""
s = s[:a] + new + s[b:]
s = s.replace("VIAS = []\n\n\ndef seg_violations", "VIAS = []\nNEAR = None\n\n\ndef seg_violations")
s = s.replace("""            ox, oy = net_v[n][i][0], net_v[n][i][1]
            for dx, dy in cands[1:]:""", """            ox, oy = net_v[n][i][0], net_v[n][i][1]
            if (n, i) in stuck: continue
            NEAR = [(m, j) for m in KK if m != n for j in range(1, len(net_v[m])) if abs(net_v[m][j][0]-ox) < 6 and abs(net_v[m][j][1]-oy) < 6]
            for dx, dy in cands[1:]:""")
s = s.replace("""                net_v[n][i][0], net_v[n][i][1] = ox, oy
    if nb == 0: break""", """                net_v[n][i][0], net_v[n][i][1] = ox, oy; stuck.add((n, i))
            NEAR = None
    if nb == 0: break""")
s = s.replace("moved = collections.Counter(); maxd = 0", "moved = collections.Counter(); maxd = 0; stuck = set()")
s = s.replace("for it in range(12):\n    nb = 0", "for it in range(12):\n    nb = 0; stuck.clear()")
open(p, 'w').write(s)
