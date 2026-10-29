p = "router/core/ribbons.py"
s = open(p).read()
a = s.index("    rest = []\n    for q in raw[1:]:")
b = s.index("    return [c0, tip] + rest")
new = '''    rest, leading = [], True
    for k, q in enumerate(raw[1:], 1):
        pr = (q[0] - c0[0]) * e_[0] + (q[1] - c0[1]) * e_[1]
        if leading and pr < reach and k < len(raw) - 1:   # a cell centre beside / behind the row: slide it out to the ribbon's side
            q = (q[0] + e_[0] * (reach - pr), q[1] + e_[1] * (reach - pr))
        else:
            leading = False
        rest.append(q)
'''
s = s[:a] + new + s[b:]
open(p, "w").write(s)
