import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from eval import drc, metrics  # noqa: E402
for b in sys.argv[1:]:
    d = Path("runs/eval/fr-keepout/smoke") / b / "s0"
    r = drc.run(d / "input.kicad_pcb", rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
    print(b, "input starved:", sum(1 for v in r["report"].get("violations", []) if v.get("type") == "starved_thermal"), "types", r["by_type"].keys() if "by_type" in r else "")
