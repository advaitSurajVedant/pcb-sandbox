f='router/core/ribbons.py'
s=open(f).read()
old='''    if laid and rep.get("astar"):
        FIELD[0].laid[rep["astar"]].append((pts, ((n - 1) * lp + w) / 2))'''
new='''    if laid and FIELD[0] is not None:
        for ly_ in ({rep["astar"]} if rep.get("astar") else set(layers)):
            FIELD[0].laid[ly_].append((pts, ((n - 1) * lp + w) / 2))'''
assert old in s
open(f,'w').write(s.replace(old,new))
