p='router/core/ribpath.py'
s=open(p).read()
s=s.replace("""            if DEBUG and sk > 0.05:
                print("  scan", round(t, 2), tuple(round(v, 2) for v in p), bool(ms[i, j]), bool(m[i, j]), "rad", round(rad, 2))
            if not (0 <= i < field.nx and 0 <= j < field.ny) or ms[i, j]:
                break
""","""            if not (0 <= i < field.nx and 0 <= j < field.ny):
                break
            if ms[i, j]:
                if sk > 0.05:   # two-row connector: pins hem the start in; the wires thread through on their own, so look further out
                    t += G
                    continue
                break
""")
s=s.replace("r1 = max(r1, t + 0.5)","r1 = max(r1, t + (4.0 if sk > 0.05 else 0.5))")
open(p,'w').write(s)
