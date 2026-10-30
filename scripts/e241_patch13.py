p = "router/core/spine.py"
s = open(p).read()
old = '''        a, c = max(ix(x - pw / 2), 0), min(max(ix(x + pw / 2) + 1, 0), nx)
        d, e = max(iy(y - ph / 2), 0), min(max(iy(y + ph / 2) + 1, 0), ny)
'''
new = '''        if RES < 0.07:   # E241 fine grid: cells whose centre lies in the pad (the +1 cell margin would close the 0.9 mm pad-row gaps)
            a, c = max(int(math.ceil((x - pw / 2 - x0) / RES - 1e-9)), 0), min(max(int(math.floor((x + pw / 2 - x0) / RES + 1e-9)) + 1, 0), nx)
            d, e = max(int(math.ceil((y - ph / 2 - y0) / RES - 1e-9)), 0), min(max(int(math.floor((y + ph / 2 - y0) / RES + 1e-9)) + 1, 0), ny)
        else:
            a, c = max(ix(x - pw / 2), 0), min(max(ix(x + pw / 2) + 1, 0), nx)
            d, e = max(iy(y - ph / 2), 0), min(max(iy(y + ph / 2) + 1, 0), ny)
'''
assert old in s
s = s.replace(old, new)
s = s.replace("LMARG = 0.02", "LMARG = 0.03")
open(p, "w").write(s)
