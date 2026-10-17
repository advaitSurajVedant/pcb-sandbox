"""pcb-foii staged test on mppt: one route, v34 + --fr-staged, CPUs 0-7,16-23. usage: foii_part2s.py run | table"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/grouping-model/step4/p2s"
B = "pcbench__mppt-2420-hc_mppt-2420-hc"
SW = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal", "--fr-staged"]
if sys.argv[1] == "run":
    src = ROOT / "runs/eval/fr-keepout@v34-e9-r1/dev-v2-rs" / B / "s0"
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (src / f"input{ext}").exists():
            shutil.copyfile(src / f"input{ext}", OUT / f"input{ext}")
    cmd = ["taskset", "-c", "0-7,16-23", "uv", "run", "python", "-m", "router.fr_keepout", str(OUT / "input.kicad_pcb"),
           str(OUT / "routed.kicad_pcb"), "300", "0"] + SW
    subprocess.run(cmd, stdout=open(OUT / "out.json", "w"), stderr=open(OUT / "err.txt", "w"), cwd=ROOT, timeout=480)
else:
    j = json.loads([x for x in (OUT / "out.json").read_text().splitlines() if x.startswith("{")][-1])
    print({k: j.get(k) for k in ("staged", "fr_final", "total_s", "freerouting_exit")})
