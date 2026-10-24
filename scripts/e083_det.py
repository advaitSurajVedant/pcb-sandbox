import json
import sys

sys.path.insert(0, ".")
from eval import metrics  # noqa: E402

o = metrics.tiers(sys.argv[1], sys.argv[2])
d = o["detail"]
print(sorted(d.keys())[:40])
for k in d:
    if any(s in k for s in ("integr", "error", "reason", "fail", "cap")):
        print(k, str(d[k])[:300])
