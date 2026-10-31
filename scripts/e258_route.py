"""E258: route the stand-in input of each given board tag with Router v40 flags (budget 360 s each, seed 0).
usage: python3 scripts/e258_route.py <tag> ..."""
import os, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V40 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]
for tag in sys.argv[1:]:
    d = ROOT / "runs/builder/e258" / tag
    env = {k: v for k, v in os.environ.items() if k != "DISPLAY"}
    env["PCB_STAGES"] = "1"
    t0 = time.time()
    r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"),
                        str(d / "out.kicad_pcb"), "360", "0"] + V40, capture_output=True, text=True, cwd=ROOT, env=env)
    (d / "run.log").write_text(r.stdout[-4000:] + "\n" + r.stderr[-4000:])
    print(tag, "done", r.returncode, round(time.time() - t0), flush=True)
