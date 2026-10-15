"""pcb-fpxu step 7 diag: which layer sets cover each connection end. Usage: lanes_diag2.py <board id>."""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import scripts.lanes_trial as T  # noqa: E402
from router.fr_keepout import plan_input  # noqa: E402

src = T._wd(sys.argv[1]) / "bare.kicad_pcb"
req = plan_input.required_path("pcbench__" + src.parent.name) or plan_input.required_path(src.parent.name)
d = plan_input.load(src, req)
c = Counter()
for cn in d["conns"]:
    for k in "ab":
        pt = cn[k]
        hit = {tuple(ly) if ly else ("ALL",) for r, ly in d["obstacles"]
               if r[0] - 1e-3 <= pt[0] <= r[2] + 1e-3 and r[1] - 1e-3 <= pt[1] <= r[3] + 1e-3}
        c[str(sorted(hit))] += 1
print(json.dumps(c))
