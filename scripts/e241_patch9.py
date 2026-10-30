p = "router/core/spine.py"
s = open(p).read()
s = s.replace("    if not free[cs] or not free[cg]:\n        return None\n", "    if os.environ.get('E241_DBG2'):\n        print('   astar s', cs, bool(free[cs]), round(float(d[cs]), 2), 'g', cg, bool(free[cg]), round(float(d[cg]), 2), free.shape, flush=True)\n    if not free[cs] or not free[cg]:\n        return None\n")
open(p, "w").write(s)
