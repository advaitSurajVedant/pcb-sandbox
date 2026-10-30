p="router/e237_trace.py"
s=open(p).read()
s=s.replace('    pts = bd["dpts"]\n    for u, v in zip(pts, pts[1:]):','    pts = bd.get("dpts") or []\n    for u, v in zip(pts, pts[1:]):',1)
s=s.replace('for a, b in zip(bd["dpts"], bd["dpts"][1:])','for a, b in zip(bd.get("dpts") or [], (bd.get("dpts") or [])[1:])',1)
open(p,"w").write(s)
