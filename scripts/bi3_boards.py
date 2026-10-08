"""pcb-bi3 informational runs: python -m scripts.bi3_boards <short> <board dir> ... (writes runs/builder/bi3/e2e/<short>)."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

for short, board in zip(sys.argv[1::2], sys.argv[2::2]):
    d = Path("runs/builder/bi3/e2e") / short
    d.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro"):
        shutil.copy(Path("data/boards") / board / ("input" + ext), d / ("input" + ext))
    p = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"),
                        str(d / "routed.kicad_pcb"), "300", "0"], capture_output=True, text=True)
    (d / "log.json").write_text(p.stdout + p.stderr[-2000:])
    try:
        j = json.loads(p.stdout.strip().splitlines()[-1])
        print(short, p.returncode, j["total_s"], j.get("fallback"), j.get("stitch", {}).get("after"))
    except Exception as e:
        print(short, p.returncode, "no json", e)
