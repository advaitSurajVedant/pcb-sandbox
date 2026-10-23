"""uv: print the DRC violations of probe shape-4 board that the starter lacks (type + items, <=6 lines)."""
import os
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval import drc, metrics  # noqa: E402

d = Path(sys.argv[1])
w = Path(os.environ.get("TMPDIR", "/tmp")) / "shaped_probe4" / "next.kicad_pcb"


def keys(p):
    r = drc.run(p, rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)["report"]
    return Counter((v["type"], v["description"][:60]) for v in (r.get("violations") or []))


a, b = keys(d / "input.kicad_pcb"), keys(w)
for k, n in (b - a).items():
    print(n, k)
