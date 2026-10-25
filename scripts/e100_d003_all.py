"""Run e100_d003.py for the 3 boards in parallel (budget 450 s each), then the summary. Prints the summary lines."""
import subprocess
import sys

R = "/home/advait/pcb-sandbox/"
ps = [subprocess.Popen(["/usr/bin/python3", R + "scripts/e100_d003.py", b, "450"], cwd=R, stdout=subprocess.DEVNULL,
                       stderr=open(R + "runs/builder/e100/d003_" + b + ".err", "w")) for b in ("PSLab", "karabas-nano", "P8000")]
for p in ps:
    p.wait()
print(subprocess.run(["/usr/bin/python3", R + "scripts/e100_d003.py", "sum"], cwd=R, capture_output=True, text=True).stdout)
sys.exit(0)
