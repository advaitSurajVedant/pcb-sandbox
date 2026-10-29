f='router/core/ribbons.py'
s=open(f).read()
old='''    P = Poly(pts)'''
new='''    P = Poly(pts)
    rep["pts"] = [[round(q[0], 2), round(q[1], 2)] for q in pts]'''
assert old in s
open(f,'w').write(s.replace(old,new,1))
