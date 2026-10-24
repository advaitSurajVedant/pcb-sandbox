"""E074 diag: where are the overfull edges? /usr/bin/python3 scripts/e074_diag.py INPUT"""
import sys
sys.path.insert(0, ".")
from router.plan.extract import extract
from router.plan.traffic import plan, tile_of
m = extract(sys.argv[1])
p = plan(m, 20.0)
g = p["grid_obj"]
W, N = g["W"], g["W"] * g["H"]
pin = set()
for c in m["conns"]:
    for e in (c["a"], c["b"]):
        pin.add(tile_of(g, e["x"], e["y"]))
kinds = {}
for t, e in p["overfull"]:
    r = e % N
    y, x = divmod(r, W)
    tiles = [(x, y)] + ([(x + 1, y)] if t == "E" else [(x, y + 1)] if t == "S" else [])
    cap = (g["capE"] if t == "E" else g["capS"] if t == "S" else g["capV"]).reshape(-1)[e if t != "V" else r]
    k = (t, "pin" if any(q in pin for q in tiles) else "free", int(cap))
    kinds[k] = kinds.get(k, 0) + 1
print(len(p["overfull"]), sorted(kinds.items()))
