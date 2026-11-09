import json, collections
d = json.load(open('runs/builder/e470/s2_padhits.json'))
c = collections.defaultdict(float)
import math
for q in d:
    c[(q['net'], q['pin'], tuple(q['pads']))] += math.dist(q['a'], q['b'])
for k, v in sorted(c.items(), key=lambda kv: -kv[1])[:16]: print(k, round(v, 1))
