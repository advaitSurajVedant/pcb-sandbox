"""E223 step 3 runner (foreground, one call per slice).
usage: python3 scripts/e223_run3.py <karabas|p8000> <outdir> [bundle_after args...]   (prints each bundle's JSON line, cut)"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
which, out = sys.argv[1], sys.argv[2]
ev = ROOT / "runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2"
if which == "karabas":
    n = "pcbench__karabas-nano_karabas-nano-revB"
    d = ev / n / "s0"
    inp = ROOT / "runs/builder/e209/rib/input.kicad_pcb"
else:
    n = [x.name for x in ev.iterdir() if "P8000" in x.name][0]
    d = ev / n / "s0"
    inp = d / "input.kicad_pcb"
plan = ROOT / "runs/builder/e209" / n / "plan.json"
start = d / "routed.kicad_pcb"
if "--from" in sys.argv:   # continue from a previous slice's board
    i = sys.argv.index("--from")
    start = ROOT / sys.argv[i + 1] / "cur.kicad_pcb"
    del sys.argv[i:i + 2]
r = subprocess.run(["/usr/bin/python3", "router/bundle_after.py", str(start), str(inp), str(plan), str(ROOT / out)] + sys.argv[3:],
                   cwd=ROOT, capture_output=True, text=True, timeout=590)
lines = [x for x in r.stdout.splitlines() if x.startswith("{")]
for x in lines:
    print(x[:700])
if r.returncode:
    print(r.stderr[-500:])
