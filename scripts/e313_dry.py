import json
import math
from pathlib import Path

d = Path("runs/builder/e313/dry")
r = json.loads((d / "plan.out").read_text().strip().splitlines()[-1])
lanes = r["lanes"]


def ln_mm(l):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(l["pts"], l["pts"][1:]))


per = {l["net"]: round(ln_mm(l), 1) for l in lanes}
out = dict(groups=len(r["groups"]), laid=r["laid"], wires=r["wires"], lane_nets=len(per), lane_mm=round(sum(per.values()), 1), per_net=per,
           lane_keys=sorted(lanes[0]))
(d / "summary.json").write_text(json.dumps(out))
print(json.dumps(out)[:900])
