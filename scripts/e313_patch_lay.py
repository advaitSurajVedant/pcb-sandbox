p = 'router/fr_keepout/lane_ribbon_lay.py'
s = open(p).read()
s = s.replace("def search(obst, Wr, s, e, turn=0.5):\n    free = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]",
              "def search(obst, Wr, s, e, turn=0.5, free=None):\n    if free is None:\n        free = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]")
s = s.replace("            obst = pad_mask(layer, skip, clr) | edge | laid_masks[layer]\n",
              "            obst = pad_mask(layer, skip, clr) | edge | laid_masks[layer]\n            free_ = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]   # once per layer, not per search\n")
s = s.replace("ridx(cn[0] + ux * t_e, cn[1] + uy * t_e), tp)", "ridx(cn[0] + ux * t_e, cn[1] + uy * t_e), tp, free_)")
s = s.replace("    for g in order:\n        bs = [bundles[i] for i in g]",
              "    for g in order:\n        print('group start %.1f s' % (time.time() - T0), file=sys.stderr, flush=True)\n        bs = [bundles[i] for i in g]")
s = s.replace("import heapq, importlib.util, json, math, sys", "import heapq, importlib.util, json, math, sys, time\nT0 = time.time()", 1)
open(p, 'w').write(s)
