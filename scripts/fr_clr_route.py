"""pcb-0suz: route one board with the frozen fr-keepout in this process. usage: fr_clr_route.py ARM INPUT OUTPUT
ARM C = control (router as it is); ARM G = keepout.clamp_dsn wrapped so min_clearance >= 0.21 mm (first pass and
every reroute round call keepout.clamp_dsn through the module). Same call as `python -m router.fr_keepout IN OUT 300 0`."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import __main__ as M  # noqa: E402
from router.fr_keepout import keepout  # noqa: E402

arm, inp, out = sys.argv[1:4]
gval = float(sys.argv[4]) if len(sys.argv) > 4 else 0.21
if arm == "G":
    _orig = keepout.clamp_dsn
    keepout.clamp_dsn = lambda text, minima: _orig(text, {**minima, "min_clearance": max(minima.get("min_clearance", 0), gval)})
elif arm != "C":
    raise SystemExit("arm must be C or G")
print(json.dumps(M.route(inp, out, 300.0, 0)))
