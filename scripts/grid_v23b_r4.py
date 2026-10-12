"""pcb-no12 R4 (informational): route one board with the full v23 command (v22 + --grid-rules), 300 s, pinned CPUs,
then score with eval.metrics.tiers. usage: grid_v23b_r4.py <suite> <board> <k> [--no-rules]
Out: runs/builder/grid-v23b/r4/<board>/r<k>/{input,routed}.kicad_pcb, router.log, score.json (one line printed)."""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
suite, board, k = sys.argv[1], sys.argv[2], sys.argv[3]
rules = "--no-rules" not in sys.argv
d = ROOT / "runs/builder/grid-v23b/r4" / board / f"r{k}"
shutil.rmtree(d, ignore_errors=True)
d.mkdir(parents=True)
rows = json.loads((ROOT / "runs/builder/grid-v23/boards.json").read_text())
src = ROOT / next(b["dir"] for b in rows if b["suite"] == suite and b["board"] == board)
for ext in (".kicad_pcb", ".kicad_pro"):
    shutil.copyfile(src / (f"input{ext}" if (src / f"input{ext}").exists() else f"placed{ext}"), d / f"input{ext}")
cmd = [sys.executable, str(ROOT / "scripts/pinrun.py"), sys.executable, "-m", "router.fr_keepout",
       str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), "300", "0", "--mask-clearance"] + (["--grid-rules"] if rules else [])
load = round(os.getloadavg()[0], 2)
t0 = time.monotonic()
rc = subprocess.call(cmd, cwd=ROOT, stdout=open(d / "router.log", "w"), stderr=subprocess.STDOUT)
wall = round(time.monotonic() - t0, 1)
os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
from eval import metrics  # noqa: E402

out = {"board": board, "k": k, "rules": rules, "rc": rc, "wall_s": wall, "load1": load}
try:
    t = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", wall)
    dt = t.get("detail", {})
    et = dt.get("error_types") or {}
    out.update({"T0": t.get("T0_integrity_ok"), "T1": t.get("T1_shorts"), "T2": t.get("T2_legal_completion"),
                "T3": sum(et.values()) if isinstance(et, dict) else None, "unconnected_legal": dt.get("unconnected_legal")})
except Exception as e:  # noqa: BLE001
    out["error"] = f"{type(e).__name__}: {str(e)[:120]}"
(d / "score.json").write_text(json.dumps(out))
print(json.dumps(out))
