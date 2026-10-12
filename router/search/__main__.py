"""python -m router.search <input> <output> <budget_s> <seed> [--rip-k K] [--state0 F --state0-s S]
[--rip-rule one|none]: prints one JSON line."""
import json
import sys

from router.search.loop import search

a = sys.argv[1:]


def opt(name, cast, default=None):
    if name in a:
        i = a.index(name)
        v = cast(a[i + 1])
        del a[i:i + 2]
        return v
    return default


k = opt("--rip-k", int, 1)
s0 = opt("--state0", str)
s0s = opt("--state0-s", float, 0.0)
rule = opt("--rip-rule", str)
print(json.dumps(search(a[0], a[1], float(a[2]), int(a[3]) if len(a) > 3 else 0, k, s0, s0s, rule)))
