p = 'router/fr_keepout/lane_ribbon_lay.py'
s = open(p).read()
old_a = "    pq = [(0.0, s, -1)]; dist = {(s, -1): 0.0}; prev = {}\n"
new_a = ("    rg = 0.3 / G\n"
         "    def hh(i, j):   # admissible A* bound: octile distance to the goal disc (step costs 1 / 1.414)\n"
         "        a, b = abs(i - e[0]), abs(j - e[1])\n"
         "        return max(0.0, (max(a, b) + 0.414 * min(a, b)) - 1.5 * rg)\n"
         "    pq = [(hh(*s), 0.0, s, -1)]; dist = {(s, -1): 0.0}; prev = {}\n")
assert old_a in s
s = s.replace(old_a, new_a, 1)
s = s.replace("        c, cell, d0 = heapq.heappop(pq)\n        if dist.get((cell, d0), 1e18) < c:",
              "        _f, c, cell, d0 = heapq.heappop(pq)\n        if dist.get((cell, d0), 1e18) < c:")
s = s.replace("heapq.heappush(pq, (nc, (ni, nj), d))", "heapq.heappush(pq, (nc + hh(ni, nj), nc, (ni, nj), d))")
open(p, 'w').write(s)
