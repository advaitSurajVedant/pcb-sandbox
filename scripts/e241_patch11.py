p = "router/core/spine.py"
s = open(p).read()
for old, new in (("min(ix(x + r_) + 1, nx)", "min(max(ix(x + r_) + 1, 0), nx)"), ("min(iy(y + r_) + 1, ny)", "min(max(iy(y + r_) + 1, 0), ny)"),
                 ("min(ix(x + pw / 2) + 1, nx)", "min(max(ix(x + pw / 2) + 1, 0), nx)"), ("min(iy(y + ph / 2) + 1, ny)", "min(max(iy(y + ph / 2) + 1, 0), ny)")):
    assert old in s
    s = s.replace(old, new)
open(p, "w").write(s)
