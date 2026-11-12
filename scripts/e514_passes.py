"""E514: Freerouting pass times and unrouted counts, rig arms v v63 Aleste runs."""
import re
from pathlib import Path
R = Path(__file__).resolve().parents[1]
V = "runs/eval/fr-keepout@v63-e14-c%d/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0"
runs = {"A0": "runs/builder/e511/A0", "A1": "runs/builder/e511/A1", "v63c1": V % 1, "v63c2": V % 2, "v63c3": V % 3}
pat = re.compile(r"pass #(\d+) .*?completed in ([0-9.]+) seconds with score [0-9.]+ \((\d+) unrouted")
for k, d in runs.items():
    out = []
    for ln in open(R / d / "fr-work/freerouting.log", errors="replace"):
        m = pat.search(ln)
        if m:
            out.append("%s:%ss/%s" % m.groups())
    print(k, " ".join(out))
