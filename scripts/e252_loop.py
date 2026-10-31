"""E252 step 1: run e252_step1 on several boards in turn. Usage: e252_loop.py <budget_s> <stem>... ; prints one line per board."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
bud = sys.argv[1]
for stem in sys.argv[2:]:
    out = ROOT / "runs/builder/e252" / stem
    subprocess.run(["uv", "run", "python", str(ROOT / "scripts/e252_step1.py"), "pcbench__" + stem, str(out), bud],
                   cwd=ROOT, capture_output=True, text=True)
    try:
        r = json.load(open(out / "res.json"))
        print(stem[:22], r["opens_before"], r["kept"], r["opens_after"], r["new_shorts"], r["new_drc"], r["seconds"], flush=True)
    except Exception as e:  # noqa: BLE001
        print(stem, "failed", e, flush=True)
