import re
p='router/bundle_core/draw.py'
s=open(p).read()
s=s.replace("from . import stubs, model\n","from . import stubs, model\nimport os\n\n# E113: default-off switch; multiplies the node caps of the bus router's path searches (1 = today's caps)\nEXP_MULT = max(1, int(os.environ.get(\"PCB_CORE_EXP_MULT\", \"1\") or 1))\n",1)
s=s.replace("max_exp=12000","max_exp=12000 * EXP_MULT").replace("max_exp=60000","max_exp=60000 * EXP_MULT")
open(p,'w').write(s)
p='router/bundle_core/stubs.py'
s=open(p).read()
s=s.replace("LAST_CAP = [False]","LAST_N = [0]  # E113: nodes expanded by the last search\nLAST_CAP = [False]",1)
s=s.replace("    LAST_CAP[0] = bool(pq) and n >= max_exp\n","    LAST_CAP[0] = bool(pq) and n >= max_exp\n    LAST_N[0] = n\n")
open(p,'w').write(s)
