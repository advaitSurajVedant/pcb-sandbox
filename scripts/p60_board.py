"""Informational run of fr-keepout (pcb-p60) on runs/builder/bi3/e2e/<name>/ into runs/builder/p60/<name>/s0/.

    uv run python scripts/p60_board.py <name>      prints one line: total_s and the fallback summary
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

name = sys.argv[1]
src = Path("runs/builder/bi3/e2e") / name
dst = Path("runs/builder/p60") / name / "s0"
dst.mkdir(parents=True, exist_ok=True)
for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    if (src / f"input{ext}").exists():
        shutil.copyfile(src / f"input{ext}", dst / f"input{ext}")
p = subprocess.run([sys.executable, "-m", "router.fr_keepout", str(dst / "input.kicad_pcb"),
                    str(dst / "routed.kicad_pcb"), "300", "0"], capture_output=True, text=True)
(dst / "err.txt").write_text(p.stderr)
line = [ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1]
(dst / "log.json").write_text(line)
d = json.loads(line)
fb = d.get("fallback") or {}
print(json.dumps({"board": name, "total_s": d["total_s"], "before": fb.get("before"), "after": fb.get("after"),
                  "added": fb.get("added"), "tried": fb.get("tried"), "stopped": fb.get("stopped"),
                  "error": fb.get("error")}))
