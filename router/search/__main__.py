"""python -m router.search <input> <output> <budget_s> <seed> [--rip-k K]: prints one JSON line."""
import json
import sys

from router.search.loop import search

a = sys.argv[1:]
k = 1
if "--rip-k" in a:
    i = a.index("--rip-k")
    k = int(a[i + 1])
    del a[i:i + 2]
print(json.dumps(search(a[0], a[1], float(a[2]), int(a[3]) if len(a) > 3 else 0, k)))
