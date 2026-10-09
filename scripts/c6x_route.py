"""pcb-c6x step 2: one board -> resave, route with plain Freerouting and v19 (router.fr_keepout), tiers; appends sample.jsonl.
usage: c6x_route.py <board> [budget_s=300]"""
import fcntl
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import kicad_py, metrics  # noqa: E402

b = sys.argv[1]
budget = sys.argv[2] if len(sys.argv) > 2 else "300"
d = ROOT / "runs/builder/c6x/b" / b
d.mkdir(parents=True, exist_ok=True)
raw = d / "orig.kicad_pcb"
inp = d / ("input2.kicad_pcb" if (d / "input2.kicad_pcb").exists() else "input.kicad_pcb")
shutil.copyfile(Path.home() / "pcb-data/pcbench" / b / "unrouted.kicad_pcb", raw)
row = {"board": b}
if not inp.exists():
    r = kicad_py.run("resave", str(raw), str(inp), timeout=150)
    if not (r.get("ok") and inp.exists()):
        row["err"] = "resave"
jobs = (("fr", [sys.executable, "-m", "eval.baselines.freerouting", str(inp), str(d / "fr.kicad_pcb"), "--budget", budget]),
        ("v19", [sys.executable, "-m", "router.fr_keepout", str(inp), str(d / "v19.kicad_pcb"), budget, "0"]))
for name, cmd in jobs:
    if "err" in row:
        break
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, timeout=float(budget) + 240)
        (d / f"{name}.err").write_text(p.stderr[-3000:])
        line = [ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1]
        secs = json.loads(line).get("total_s") or float(budget)
        t = metrics.tiers(inp, d / f"{name}.kicad_pcb", secs)
        dd = t["detail"]
        row[name] = {"s": round(secs, 1), "T0": t["T0_integrity_ok"], "T1": t["T1_shorts"], "T2": t["T2_legal_completion"],
                     "T3": t["T3_drc_errors"], "unconn": dd.get("unconnected_legal")}
    except Exception as e:
        row[name] = {"err": str(e)[:150]}
raw.unlink(missing_ok=True)
with open(ROOT / "runs/builder/c6x/sample.jsonl", "a") as f:
    fcntl.flock(f, fcntl.LOCK_EX)
    f.write(json.dumps(row) + "\n")
