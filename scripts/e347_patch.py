import re
p="router/fr_keepout/lane_ribbon_lay.py"
s=open(p).read()
s=s.replace("def search(obst, Wr, s, e, turn=0.5, free=None, lab=None):","def search(obst, Wr, s, e, turn=0.5, free=None, lab=None, guide=None):",1)
s=s.replace("        return max(0.0, (max(a, b) + 0.414 * min(a, b)) - 1.5 * rg)\n","        return max(0.0, (max(a, b) + 0.414 * min(a, b)) - 1.5 * rg) * (0.3 if guide is not None else 1.0)\n",1)
s=s.replace("            nc = c + (1.414 if dx and dy else 1.0) + (turn","            nc = c + (1.414 if dx and dy else 1.0) * (0.3 if guide is not None and guide[ni, nj] else 1.0) + (turn",1)
open(p,"w").write(s)
