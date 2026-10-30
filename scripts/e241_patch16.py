p="router/e237_trace.py"
s=open(p).read()
old='    def fn(c, ob, bd, accepted, acc, vias_all, grid, prm):\n'
assert old in s
s=s.replace(old,old+'        bd["dpts"] = bd.get("dpts") or []\n',1)
open(p,"w").write(s)
