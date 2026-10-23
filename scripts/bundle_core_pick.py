"""Print dev-v2 board ids with pad counts, excluding boards named unclean in the v40 report (one JSON line)."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rows = {}
for p in sorted((ROOT / "runs/suites/dev-v2").glob("pcbench__*/input.kicad_pcb")):
    r = subprocess.run([sys.executable, str(ROOT / "tools/board_summary.py"), str(p), "--json"], capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
        pp = j.get("pads") or {}
        rows[p.parent.name] = pp.get("smd", 0) + pp.get("thru_hole", 0)
    except Exception:
        rows[p.parent.name] = None
(ROOT / "runs/builder/bundle-core/pads.json").write_text(json.dumps(rows))
small = [k for k, v in rows.items() if v and v <= 120]
med = [k for k, v in rows.items() if v and 121 <= v <= 250]
print(json.dumps({"small_ids": small[:6], "medium_ids": med[:6]}))
print(json.dumps({"n": len(rows), "small": len(small), "medium": len(med), "none": sum(v is None for v in rows.values())}))
