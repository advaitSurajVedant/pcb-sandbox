"""E271: route alone_stub_in.kicad_pcb (bundle nets + exit stubs) with Router v40 flags -> routed_stub.kicad_pcb. Informational.
usage: python3 scripts/e271_run.py <board-prefix> [budget_s]"""
import os, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
V40 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]
pre = sys.argv[1]
budget = sys.argv[2] if len(sys.argv) > 2 else "540"
full = next(p.name for p in (ROOT / "runs/builder/e270").iterdir() if pre in p.name)
d = ROOT / "runs/builder/e270" / full / "s0"
env = {k: v for k, v in os.environ.items() if k != "DISPLAY"}
t0 = time.time()
r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "alone_stub_in.kicad_pcb"),
                    str(d / "routed_stub.kicad_pcb"), budget, "0"] + V40, capture_output=True, text=True, cwd=ROOT, env=env)
(d / "run_stub.log").write_text(r.stdout[-4000:] + "\n" + r.stderr[-4000:])
print(full, "done", r.returncode, round(time.time() - t0), flush=True)
