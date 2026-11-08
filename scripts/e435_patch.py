import re
p="router/e434_finisher.py"
s=open(p).read()
s=s.replace("def grid(cap_s, via_cost=None):","def grid(cap_s, via_cost=None, more=()):")
s=s.replace("str(cap_s)] + extra,","str(cap_s)] + extra + list(more),")
a=s.index("        res2 = grid(200, 8)")
b=s.index("        if res2.get(\"ok\"):")
new='''        res2 = grid(40, None, ["grid-fine"])   # fine arm: grid-fine (0.05 mm window), cap 40 s, via cost 25
        row["fine"] = {"args": extra + ["grid-fine", "cap=40", "via_cost=25"], **{k: v for k, v in res2.items() if k in keys},
                       "reason": "path" if res2.get("ok") else ("cap hit (40 s)" if res2.get("capped") else "window too big (fell back: none)" if res2.get("error") == "window too big" else "search exhausted" if res2.get("error") == "no path" else res2.get("error"))}
'''
s=s[:a]+new+s[b:]
open(p,"w").write(s)
