p = "router/core/spine.py"
s = open(p).read()
s = s.replace("free.shape, flush=True)", "free.shape, 'win', round(float(d.max()), 2), 'near', [round(float(v), 2) for v in d[cs[0]-3:cs[0]+4:3, cs[1]-3:cs[1]+4:3].ravel()], flush=True)")
open(p, "w").write(s)
