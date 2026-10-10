"""Width/layer/kind histogram of copper in routed that the prune loop deleted (pcb-3yu, informational)."""
import os
import sys
from collections import Counter

sys.path.insert(0, os.getcwd())
from eval import geom, metrics, sexpr  # noqa: E402

routed, legal = sys.argv[1], sys.argv[2]
t = sexpr.parse_file(routed)
metrics._normalize_uuids(t)
keep = {geom.uuid_of(c) for c in geom.copper(sexpr.parse_file(legal))}
tot, dele = Counter(), Counter()
for c in geom.copper(t):
    w = sexpr.find(c, "width") or sexpr.find(c, "size")
    k = (sexpr.head(c), w[1] if w is not None else None)
    tot[k] += 1
    if geom.uuid_of(c) not in keep:
        dele[k] += 1
for k, n in sorted(tot.items(), key=lambda x: -x[1]):
    print(k, "total", n, "deleted", dele[k])

nets = metrics.item_nets(t)
dn = Counter(nets.get(geom.uuid_of(c), "?") for c in geom.copper(t) if geom.uuid_of(c) not in keep)
print(len(dn), "nets with deleted copper:", dn.most_common(12))
