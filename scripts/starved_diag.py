"""Diagnose starved_thermal DRC items on a routed board. Prints one line per board; details to a json file."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from eval import drc, metrics  # noqa: E402

out = {}
for b in sys.argv[1:]:
    d = Path("runs/eval/fr-keepout/smoke") / b / "s0"
    r = drc.run(d / "routed.kicad_pcb", rules_from=d / "input.kicad_pcb",
                severity_overrides=metrics.POLICY, return_report=True)
    st = [v for v in r["report"].get("violations", []) if v.get("type") == "starved_thermal"]
    out[b] = [{"desc": v.get("description"),
               "items": [(i.get("description"), i.get("pos")) for i in v.get("items", [])]} for v in st]
Path("runs/builder/starved_diag.json").parent.mkdir(parents=True, exist_ok=True)
Path("runs/builder/starved_diag.json").write_text(json.dumps(out, indent=1))
for b, v in out.items():
    print(b, len(v), json.dumps(v[:2])[:400])
