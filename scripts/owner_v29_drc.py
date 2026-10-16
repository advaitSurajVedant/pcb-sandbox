"""pcb-8ynd: DRC of the grid path written by owner_v29.py (o2) vs kept: new violations by type.
usage: uv run python scripts/owner_v29_drc.py <work dir> ..."""
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
from eval import drc, metrics  # noqa: E402


def viol(p):
    r = drc.run(Path(p), severity_overrides=metrics.POLICY, return_report=True)["report"]
    out = []
    for k in ("violations", "unconnected_items"):
        for v in r.get(k) or []:
            its = [(i.get("description") or "")[:70] for i in v.get("items", [])]
            out.append((v.get("type"), v.get("severity"), " | ".join(its)))
    return out


for d in sys.argv[1:]:
    a, b = viol(d + "/kept.kicad_pcb"), viol(d + "/o2.kicad_pcb")
    ca = collections.Counter(a)
    new = [x for x in b if ca[x] == 0]
    print(d[-40:], "kept", len(a), "o2", len(b))
    for x in new[:6]:
        print("  NEW", x)
