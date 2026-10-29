p = "router/core/ribbons.py"
s = open(p).read()
s = s.replace("eA = P.S[1] if P.S[1] <= ESC + 0.5 else 0.0 ", "eA = min(ESC, P.S[1]) if len(ea) >= 2 else 0.0 ")
s = s.replace("eB = P.len - P.S[-2] if P.len - P.S[-2] <= ESC + 0.5 else 0.0", "eB = min(ESC, P.len - P.S[-2]) if len(eb) >= 2 else 0.0")
open(p, "w").write(s)
