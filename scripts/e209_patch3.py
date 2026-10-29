p = "router/core/ribbons.py"
s = open(p).read()
s = s.replace('''    sA = min(max(abs(qa[i] - off[i]) for i in range(n)) + 0.4, 0.45 * P.len)
    sB = min(max(abs(qb[i] - off[i]) for i in range(n)) + 0.4, 0.45 * P.len)''', '''    eA = P.S[1] if P.S[1] <= ESC + 0.5 else 0.0   # straight out of the pin row up to here, wires at the pads' own sideways spots
    eB = P.len - P.S[-2] if P.len - P.S[-2] <= ESC + 0.5 else 0.0
    sA = min(eA + max(abs(qa[i] - off[i]) for i in range(n)) + 0.4, 0.45 * P.len)
    sB = min(eB + max(abs(qb[i] - off[i]) for i in range(n)) + 0.4, 0.45 * P.len)''')
s = s.replace("        kn = [(sA, off[i])]", "        kn = [(eA, qa[i]), (sA, off[i])]")
s = s.replace("        kn += [(P.len - sB, off[i])]", "        kn += [(P.len - sB, off[i]), (P.len - eB, qb[i])]")
s = s.replace("for s in P.S if sA < s < P.len - sB})", "for s in P.S if eA < s < P.len - eB})")
open(p, "w").write(s)
