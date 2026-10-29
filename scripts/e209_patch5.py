p = "router/core/ribbons.py"
s = open(p).read()
old = s[s.index("    tip = (c0[0] + e_[0] * ESC"):s.index("    return [c0, tip] + rest")]
new = '''    pitch = max(math.hypot(ends[k + 1][0] - ends[k][0], ends[k + 1][1] - ends[k][1]) for k in range(len(ends) - 1)) if len(ends) > 1 else 0
    reach = ESC + 0.5 * (len(ends) - 1) * min(pitch, 1.0)   # clear of the pads and of the ribbon's own width
    tip = (c0[0] + e_[0] * reach, c0[1] + e_[1] * reach)
    rest = []
    for q in raw[1:]:
        pr = (q[0] - c0[0]) * e_[0] + (q[1] - c0[1]) * e_[1]
        if not rest and pr < reach:   # a cell centre close to / behind the row: slide it out to the ribbon's side
            q = (q[0] + e_[0] * (reach - pr), q[1] + e_[1] * (reach - pr))
            if len(raw) > 2 and q is raw[-1]:
                break
        rest.append(q)
        if pr >= reach:
            pass
'''
s = s.replace(old, new)
open(p, "w").write(s)
