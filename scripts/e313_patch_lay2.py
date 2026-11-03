p = 'router/fr_keepout/lane_ribbon_lay.py'
s = open(p).read()
s = s.replace("def search(obst, Wr, s, e, turn=0.5, free=None):",
              "def search(obst, Wr, s, e, turn=0.5, free=None, lab=None):", 1)
old = "    pq = [(0.0, s, -1)]; dist = {(s, -1): 0.0}; prev = {}\n"
new = ("    if lab is not None:   # exact prune: a path needs start and goal in one connected piece of the cells any direction can use\n"
       "        r = int(0.3 / G) + 1\n"
       "        win = lab[max(e[0] - r, 0):e[0] + r + 1, max(e[1] - r, 0):e[1] + r + 1]\n"
       "        if lab[s] == 0 or not (win == lab[s]).any():\n"
       "            return None\n") + old
assert old in s
s = s.replace(old, new, 1)
s = s.replace("            free_ = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]   # once per layer, not per search\n",
              "            free_ = [~binary_dilation(obst, structure=line_elem(d, Wr)) for d in range(8)]   # once per layer, not per search\n"
              "            lab_ = label(np.any(free_, axis=0), structure=np.ones((3, 3), int))[0]\n")
s = s.replace("tp, free_)", "tp, free_, lab_)")
s = s.replace("                    if not cand or len(cand) * G < MIN_RUN:\n                        continue\n",
              "                    if not cand:\n                        break   # no route at all: the other turn cost explores the same states and fails too\n"
              "                    if len(cand) * G < MIN_RUN:\n                        continue\n")
s = s.replace("from scipy.ndimage import binary_dilation", "from scipy.ndimage import binary_dilation, label")
open(p, 'w').write(s)
