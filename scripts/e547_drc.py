"""E547: DRC of the locked-copper board (designer copper of 12 nets on the bare input) under the board's own rules.
usage: uv run python scripts/e547_drc.py -> runs/builder/e547/drc.json (types count; violations naming a locked net)."""
import json, collections, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from eval import drc, metrics
E = ROOT / "runs/builder/e547"
nets = json.load(open(E / "nets.json"))["nets"]
b = Path(sys.argv[1]) if len(sys.argv) > 1 else E / "locked.kicad_pcb"
rep = drc.run(b, rules_from=E / "dry/input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
vs = [v for v in (rep["report"].get("violations") or []) if not drc._is_excluded(v)]
types = collections.Counter(v.get("type") for v in vs)
txt = [json.dumps(v) for v in vs]
touch = [v for v, t in zip(vs, txt) if any(n.strip("/") in t for n in nets)]
tt = collections.Counter(v.get("type") for v in touch)
out = dict(errors=rep.get("errors"), shorts=rep.get("shorts"), types=dict(types), touching_locked_nets=dict(tt))
(E / ("drc-bare.json" if len(sys.argv) > 1 else "drc.json")).write_text(json.dumps(dict(out, examples=touch[:10]), indent=1))
print(json.dumps(out))
