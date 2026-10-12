"""pcb-w2nj: open count of the board straight after Freerouting's SES import (before legalize), stored run 2, so
'no copper joined it' (class C) can be told from 'dropped by legalize'. Prints one JSON line."""
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, kicad_py, metrics  # noqa: E402

OUT = ROOT / "runs/builder/led-open/import"
OUT.mkdir(parents=True, exist_ok=True)
src = ROOT / "runs/eval/placement-v4-place-v2-e7-r2/place-v2/LED_port-status_LED_port-status/fr-work"
for n in ("board.kicad_pcb", "board.kicad_pro", "board.ses"):
    shutil.copy(src / n, OUT / n)
kicad_py.run("import-ses", OUT / "board.kicad_pcb", OUT / "board.ses", OUT / "imported.kicad_pcb")
shutil.copy(OUT / "board.kicad_pro", OUT / "imported.kicad_pro")
r = drc.run(OUT / "imported.kicad_pcb", rules_from=OUT / "board.kicad_pcb", severity_overrides=metrics.POLICY,
            return_report=True)
rep = r["report"]
print(json.dumps({"unconnected": r["unconnected"],
                  "errors": dict(Counter(v.get("type") for v in rep.get("violations") or []))}))
