p = 'router/fr_keepout/lane_ribbon_lay.py'
s = open(p).read()
s = s.replace("    goal = None\n    while pq:\n        _f, c, cell, d0 = heapq.heappop(pq)\n",
              "    goal = None\n    pops = 0\n    while pq:\n        _f, c, cell, d0 = heapq.heappop(pq)\n"
              "        pops += 1\n        if pops > MAX_POPS:   # a search that floods the board without reaching the goal is a failure; stop it\n            return None\n", 1)
s = s.replace("MIN_RUN = 2.0", "MIN_RUN = 2.0\nMAX_POPS = 400000", 1)
open(p, 'w').write(s)
