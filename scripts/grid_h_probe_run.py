"""pcb-no12: run the H4 probe: patch the probe copy's output file, run one replay of pwm with ARC,MASK,H4, print the top lines."""
import os
import subprocess
from pathlib import Path

R = Path(__file__).resolve().parents[1]
out = R / "runs/builder/grid-v23b/h4probe.txt"
p = R / "scripts/gridroute_hp.py"
t = p.read_text().replace("file=sys.stderr)", f"file=open('{out}', 'a'))")
p.write_text(t)
b = (R / "scripts/grid_h_board.py").read_text().replace("gridroute_h.py", "gridroute_hp.py")
(R / "scripts/grid_hp_board.py").write_text(b)
out.unlink(missing_ok=True)
d = "runs/eval/fr-keepout@v22-e7-c1/dev-v2/pcbench__pwm-2420-lus_pwm-2420-lus/s0"
subprocess.run(["uv", "run", "python", "scripts/grid_hp_board.py", "dev-v2", "pcbench__pwm-2420-lus_pwm-2420-lus", d, "1", "probe", "ARC,MASK,H4"],
               cwd=R, env=dict(os.environ, GRIDX="ARC,MASK,H4"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
lines = out.read_text().splitlines() if out.exists() else []
print(len(lines))
rows = sorted(lines, key=lambda l: -int(l.split()[1]))
print("\n".join(rows[:10]))
