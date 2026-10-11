"""pcb-2zca step 2: DRC of the input board itself (before any routing), same call as legalize; counts by type
for the given boards (P side input). Prints one JSON line per board."""
import collections
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, metrics  # noqa: E402

P = ROOT / "runs/eval/placement-v4-place-v1-p1/place-v1"
for b in sys.argv[1:]:
    inp = P / b / "fr-work" / "input.kicad_pcb"
    r = drc.run(inp, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    c = collections.Counter(v.get("type") for v in r["report"].get("violations") or []
                            if v.get("severity") == "error" and not drc._is_excluded(v))
    print(json.dumps({"board": b[:24], "errors": r["errors"], "by_type": dict(c)}))
