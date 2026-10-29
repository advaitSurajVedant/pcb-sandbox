f='router/core/ribbons.py'
s=open(f).read()
old='''    order = sorted(range(n), key=lambda i: qa[i])'''
new='''    order = sorted(range(n), key=lambda i: qa[i])
    rep["order_b"] = "same" if order == sorted(range(n), key=lambda i: qb[i]) else (
        "rev" if order == sorted(range(n), key=lambda i: -qb[i]) else "mixed")'''
assert old in s
open(f,'w').write(s.replace(old,new))
